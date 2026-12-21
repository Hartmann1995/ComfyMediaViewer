"""Exercise prompt graph selection through details, template export and disk indexing."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import server


def node(kind, **inputs):
    return {"class_type": kind, "inputs": inputs}


def switched_graph(kind="BOOLConstant", value=True):
    return {
        "flag": node(kind, value=value),
        "base": node("CheckpointLoaderSimple", ckpt_name="base.safetensors"),
        "alt": node("CheckpointLoaderSimple", ckpt_name="alt.safetensors"),
        "style": node("LoraLoaderModelOnly", model=["alt", 0],
                      lora_name="style.safetensors", strength_model=0.7),
        "model": node("ComfySwitchNode", switch=["flag", 0],
                      on_false=["style", 0], on_true=["base", 0]),
        "sky": node("CLIPTextEncode", text="sunny sky", clip=["base", 1]),
        "blur": node("CLIPTextEncode", text="blurry", clip=["base", 1]),
        "pos": node("ComfySwitchNode", switch=["flag", 0],
                    on_true=["sky", 0], on_false=["blur", 0]),
        "z": node("EmptyLatentImage", width=512, height=512),
        "k": node("KSampler", model=["model", 0], steps=25, latent_image=["z", 0],
                  positive=["pos", 0], negative=["blur", 0]),
        "decode": node("VAEDecode", samples=["k", 0], vae=["base", 2]),
        "save": node("SaveImage", images=["decode", 0]),
    }


def save_prompt(path, graph, size=8):
    from PIL.PngImagePlugin import PngInfo

    metadata = PngInfo()
    metadata.add_text("prompt", json.dumps(graph))
    server.Image.new("RGB", (size, size)).save(path, pnginfo=metadata)


class ScalarOutputs(unittest.TestCase):
    def test_expression_uses_each_output_slot_before_the_next_operation(self):
        for text, result in (("41/2", 20.5), ("-41/2", -20.5), ("0", 0.0)):
            graph = {
                "x": node("ComfyMathExpression", expression=text),
                "twice": node("ComfyMathExpression", expression="a*2", **{"values.a": ["x", 1]}),
                "other": node("ThirdPartyMathExpression", expression=text),
            }
            read = server._prompt_scalar_reader(graph)
            with self.subTest(text=text):
                for slot, expected in enumerate((result, int(result), bool(result))):
                    self.assertIs(type(read(["x", slot])), type(expected))
                    self.assertEqual(server._const_of(graph, ["x", slot]), expected)
                self.assertEqual(read(["twice", 1]), int(result) * 2)
                self.assertEqual(read(["other", 1]), result)
                for slot in (-1, 3, True, "0"):
                    self.assertIsNone(read(["x", slot]))

    def test_depth_and_cycle_protection_are_independent_of_cache_order(self):
        limit = server._RESOLVE_MAX_DEPTH
        graph = {str(i): node("PrimitiveInt", value=[str(i + 1), 0]) for i in range(limit)}
        graph[str(limit)] = node("PrimitiveInt", value=23)
        graph["cycle"] = node("ComfyMathExpression", expression="a", **{"values.a": ["cycle", 0]})
        for order in (("0", "1"), ("1", "0")):
            read = server._prompt_scalar_reader(graph)
            for key in order:
                self.assertEqual(read([key, 0]), None if key == "0" else 23)
            self.assertIsNone(read(["cycle", 0]))

    def test_invalid_math_and_nonfinite_numbers_are_unknown(self):
        for expression in ("missing", "1/0", "1e999 > 1", "a.real", "2**10000000"):
            node_map = {"x": node("ComfyMathExpression", expression=expression)}
            self.assertIsNone(server._const_of(node_map, ["x", 0]), expression)
        for value in (float("nan"), float("inf"), float("-inf")):
            self.assertIsNone(server._const_of({}, value))

    def test_bad_slots_and_unknown_nested_switches_do_not_write_steps(self):
        graph = switched_graph()
        graph["n"] = node("PrimitiveInt", value=12)
        graph["dynamic"] = node("ComfySwitchNode", switch=["missing", 0], on_true=7, on_false=4)
        graph["math"] = node("ComfyMathExpression", expression="a*2", **{"values.a": ["dynamic", 0]})
        for source in (["n", 1], ["math", 1], ["math", 9]):
            graph["k"]["inputs"]["steps"] = source
            parsed = server.parse_comfy_prompt(graph)
            self.assertNotIn("steps", parsed)
            self.assertIn("steps", parsed["_unresolved"])


class SwitchedPaths(unittest.TestCase):
    @unittest.skipUnless(server.HAS_PIL, "Pillow required")
    def test_details_index_and_template_agree_on_both_arms(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "photo.png"
            for kind in ("PrimitiveBoolean", "BOOLConstant", "easy boolean"):
                for flag in (True, False):
                    with self.subTest(kind=kind, flag=flag):
                        save_prompt(path, switched_graph(kind, flag))
                        parsed = server.parse_meta(server.png_meta(path))
                        index = server._index_entry(path, path.stat())
                        expected_model = "base.safetensors" if flag else "alt.safetensors"
                        expected_style = "" if flag else "style.safetensors (0.7)"
                        expected_pos = "sunny sky" if flag else "blurry"
                        self.assertEqual(parsed["model"], expected_model)
                        self.assertEqual(index["model"], expected_model)
                        self.assertEqual("; ".join(parsed.get("loras", [])), expected_style)
                        self.assertEqual(index["loras"], expected_style)
                        self.assertEqual((parsed["positive"], parsed["negative"]),
                                         (expected_pos, "blurry"))
                        self.assertEqual((index["pos"], index["neg"]), (expected_pos, "blurry"))
                        clips = [{"type": "CLIPTextEncode", "id": i, "widgets_values": ["old"]}
                                 for i in (1, 2)]
                        server._apply_parsed({"nodes": clips}, parsed)
                        self.assertEqual([c["widgets_values"][0] for c in clips],
                                         [expected_pos, "blurry"])

    def test_impact_selection_and_disabled_slots_filter_shared_edges(self):
        graph = switched_graph()
        graph["pos"] = node("ImpactSwitch", select=2, input1=["blur", 0], input2=["join", 0])
        graph["join"] = node("ZML_SelectTextV2", 文本1=["sky", 0], 文本2=["blur", 0], 启用2=False)
        parsed = server.parse_comfy_prompt(graph)
        self.assertEqual((parsed["positive"], parsed["negative"]), ("sunny sky", "blurry"))

    def test_dual_encoder_negative_fields_survive_a_switch(self):
        graph = switched_graph()
        graph["blur"] = node("TextEncodeQwenImage21", prompt="wrong", negative_prompt="blurry")
        graph["neg"] = node("ComfySwitchNode", switch=True, on_true=["blur", 1], on_false=["sky", 0])
        graph["k"]["inputs"]["negative"] = ["neg", 0]
        parsed = server.parse_comfy_prompt(graph)
        self.assertEqual((parsed["positive"], parsed["negative"]), ("sunny sky", "blurry"))

    def test_unresolved_switches_leave_only_affected_template_fields_untouched(self):
        graph = switched_graph("RuntimeBoolean")
        graph["k"]["inputs"]["steps"] = ["steps", 0]
        graph["steps"] = node("ComfySwitchNode", switch=["flag", 0], on_false=10, on_true=20)
        parsed = server.parse_comfy_prompt(graph)
        for key in ("model", "loras", "positive", "steps"):
            self.assertNotIn(key, parsed)
        self.assertNotIn("positive", parsed.get("_empty", []))
        template = {"nodes": [
            {"id": 1, "type": "CheckpointLoaderSimple", "widgets_values": ["old model"]},
            {"id": 2, "type": "CLIPTextEncode", "widgets_values": ["old positive"]},
            {"id": 3, "type": "CLIPTextEncode", "widgets_values": ["old negative"]},
            {"id": 4, "type": "KSampler", "widgets_values": [0, "fixed", 7]},
        ]}
        report = server._apply_parsed(template, parsed)
        self.assertEqual([x["widgets_values"] for x in template["nodes"]],
                         [["old model"], ["old positive"], ["blurry"], [0, "fixed", 7]])
        self.assertEqual({s["name"] for s in report["skipped"]},
                         {"模型", "LoRA", "正向提示词", "步数"})

    @unittest.skipUnless(server.HAS_PIL, "Pillow required")
    def test_version_34_disk_cache_is_reparsed_then_reused(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder).resolve()
            path = base / "photo.png"
            save_prompt(path, switched_graph())
            cache = base / "prompt_index.json"
            old = dict(server._index_entry(path, path.stat()), model="alt.safetensors",
                       pos="sunny sky\nblurry", loras="style.safetensors (0.7)")
            cache.write_text(json.dumps({"root": str(base), "map": {str(path): old}, "pver": 34}),
                             encoding="utf-8")
            self.assertGreater(server.PARSER_VER, 34)
            for expected_calls in (1, 0):
                cold = dict(server.IDX, root=None, map={}, built_at=0)
                with patch.multiple(server, STATE={"root": str(base)}, IDX=cold, IDX_GEN=[1],
                                    IDX_FILE=cache, IDX_THREAD=[None]), \
                        patch.object(server, "hidden_snapshot", return_value=()), \
                        patch.object(server, "_index_entry", wraps=server._index_entry) as parse:
                    server.ensure_index()
                    server.IDX_THREAD[0].join(5)
                    self.assertFalse(server.IDX_THREAD[0].is_alive())
                    self.assertEqual(parse.call_count, expected_calls)
                    current = json.loads(cache.read_text("utf-8"))
                    self.assertEqual(current["pver"], server.PARSER_VER)
                    for table in (server.IDX, current):
                        entry = table["map"][str(path)]
                        self.assertEqual((entry["model"], entry["loras"], entry["pos"], entry["neg"]),
                                         ("base.safetensors", "", "sunny sky", "blurry"))


class SavedOutputs(unittest.TestCase):
    def setUp(self):
        self.graph = switched_graph()
        self.graph["save"]["inputs"]["filename_prefix"] = "folder/draft"
        self.graph.update({
            "resize": node("ImageScaleBy", image=["decode", 0], scale_by=1.25),
            "encode": node("VAEEncode", pixels=["resize", 0], vae=["base", 2]),
            "refine": node("KSamplerAdvanced", model=["style", 0], steps=8,
                           latent_image=["encode", 0], positive=["sky", 0], negative=["blur", 0]),
            "out": node("VAEDecode", samples=["refine", 0], vae=["base", 2]),
            "final": node("SaveImage", images=["out", 0], filename_prefix="folder/draft_final"),
        })

    def parse(self, name, size=640):
        meta = {"prompt": json.dumps(self.graph), "IHDR": f"{size} x {size}"}
        return server.parse_meta(meta, filename=name)

    def test_saved_stage_and_final_png_have_different_recipes(self):
        for _ in range(2):
            self.graph = dict(reversed(list(self.graph.items())))
            first = self.parse("draft_00001_.png", 512)
            last = self.parse("draft_final_00001_.png")
            for p in (first, last):
                self.assertFalse(p.get("_sampler_order_ambiguous"))
                self.assertEqual((p["positive"], p["negative"]), ("sunny sky", "blurry"))
            self.assertFalse(first.get("models") or first.get("loras"))
            self.assertEqual([s["steps"] for s in last["models"]], [25, 8])
            self.assertEqual(last["loras"], ["style.safetensors (0.7)"])
            self.assertEqual(last["size_out"], "640 x 640")

    @unittest.skipUnless(server.HAS_PIL, "Pillow required")
    def test_index_uses_saved_file_name(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, size, loras in (("draft_00001_.png", 512, ""),
                                      ("draft_final_00001_.png", 640, "style.safetensors (0.7)")):
                path = Path(folder) / name
                save_prompt(path, self.graph, size)
                entry = server._index_entry(path, path.stat())
                self.assertEqual((entry["pos"], entry["neg"], entry["loras"]),
                                 ("sunny sky", "blurry", loras))

    def test_estimated_decode_size_does_not_override_unique_filename(self):
        result = self.parse("draft_final_00001_.png", 1280)
        self.assertFalse(result.get("_sampler_order_ambiguous"))
        self.assertEqual(result["size_out"], "640 x 640")
        self.assertFalse(result["size_out_exact"])
        self.assertEqual((result["positive"], result["negative"]), ("sunny sky", "blurry"))
        self.assertEqual(result["loras"], ["style.safetensors (0.7)"])

    def test_known_size_conflict_keeps_candidates(self):
        # 明确指定宽高后，保存尺寸不再依赖上游 VAE 的解码倍率。
        self.graph["fixed"] = node("ImageScale", image=["decode", 0], width=512, height=512)
        self.graph["save"]["inputs"]["images"] = ["fixed", 0]
        self.assertFalse(self.parse("draft_00001_.png", 512).get("_sampler_order_ambiguous"))
        self.assertTrue(self.parse("draft_00001_.png", 640)["_sampler_order_ambiguous"])

    def test_uncertain_file_or_prefix_does_not_pick_a_save(self):
        for name in (None, "renamed.png", "draft_final_00001_.webp"):
            self.assertTrue(self.parse(name)["_sampler_order_ambiguous"])
        for prefix in ("other/draft_final", ["unknown", 0], "%date%", None):
            self.graph["save"]["inputs"]["filename_prefix"] = prefix
            p = self.parse("draft_final_00001_.png")
            self.assertTrue(p["_sampler_order_ambiguous"])
            self.assertNotIn("loras", p)

    def test_mixed_save_types_keep_candidates(self):
        self.graph["save"]["class_type"] = "JosiaMediaSave"
        self.assertTrue(self.parse("draft_final_00001_.png")["_sampler_order_ambiguous"])


class ImageDimensions(unittest.TestCase):
    def test_proportional_and_noop_scale_before_relative_resize(self):
        for w, h, expected in ((0, 1280, "1280 x 640"), (2560, 0, "1280 x 640"),
                               (0, 2400, "2400 x 1200"), (0, ["missing", 0], None),
                               (0, 0, "400 x 200"), (1500, 600, "750 x 300")):
            with self.subTest(w=w, h=h):
                graph = switched_graph()
                graph["z"] = node("EmptyLatentImage", width=800, height=400)
                graph["scale"] = node("ImageScale", image=["decode", 0], width=w, height=h)
                graph["by"] = node("ImageScaleBy", image=["scale", 0], scale_by=.5)
                graph["save"] = node("SaveImage", images=["by", 0])
                parsed = server.parse_comfy_prompt(graph)
                self.assertEqual(parsed["size"], "800 x 400")
                self.assertEqual(parsed.get("size_out"), expected)
                self.assertEqual(parsed["size_out_exact"], bool(w and h))

    def test_conflicting_saves_and_unknown_input_are_not_exact(self):
        graph = switched_graph()
        graph["scale"] = node("ImageScale", image=["decode", 0], width=1920, height=1080)
        graph["second"] = node("SaveImage", images=["scale", 0])
        parsed = server.parse_comfy_prompt(graph)
        self.assertNotIn("size_out", parsed)
        self.assertFalse(parsed["size_out_exact"])
        self.assertIsNone(server._scaled_dimensions(
            node("ImageScale", width=0, height=960), None, lambda v: v))


class EcosystemParserAndIndexUpgrades(unittest.TestCase):
    def test_wanvideo_loader_lora_prompt_and_sampler(self):
        graph = {
            "1": node("WanVideoModelLoader", model="wan2.1_i2v_720p_bf16.safetensors"),
            "2": node("WanVideoLoraSelect", lora="motion_boost.safetensors", strength=0.75),
            "3": node("WanVideoLoraSelectMulti", lora_0="style_a.safetensors", strength_0=0.5,
                      lora_1="none", strength_1=1.0),
            "4": node("WanVideoSetLoRAs", model=["1", 0], lora=["2", 0], prev_lora=["3", 0]),
            "5": node("WanVideoTextEncode", positive_prompt="ocean sunset waves",
                      negative_prompt="blurry, static"),
            "6": node("WanVideoEmptyEmbeds", width=1280, height=720, num_frames=81),
            "7": node("WanVideoSampler", model=["4", 0], text_embeds=["5", 0], image_embeds=["6", 0],
                      steps=30, cfg=5.0, seed=98765, scheduler="unipc"),
            "8": node("VHS_VideoCombine", images=["7", 0]),
        }
        parsed = server.parse_comfy_prompt(graph)
        self.assertEqual(parsed["model"], "wan2.1_i2v_720p_bf16.safetensors")
        self.assertIn("motion_boost.safetensors (0.75)", parsed["loras"])
        self.assertIn("style_a.safetensors (0.5)", parsed["loras"])
        self.assertEqual(parsed["positive"], "ocean sunset waves")
        self.assertEqual(parsed["negative"], "blurry, static")
        self.assertEqual(parsed["size"], "1280 x 720")
        self.assertEqual(parsed["steps"], 30)
        self.assertEqual(parsed["cfg"], 5.0)
        self.assertEqual(parsed["seed"], 98765)
        self.assertEqual(parsed["scheduler"], "unipc")

    def test_nunchaku_flux_sdxl_dual_text_and_beta_scheduler(self):
        flux = {
            "1": node("NunchakuFluxDiTLoader", model_path="svdq-int4-flux.1-dev"),
            "2": node("NunchakuFluxLoraLoader", model=["1", 0], lora_name="detail.safetensors", lora_strength=0.6),
            "3": node("CLIPTextEncodeFlux", t5xxl="cinematic neon rain", clip_l="cyberpunk street", guidance=3.5),
            "4": node("BasicGuider", model=["2", 0], conditioning=["3", 0]),
            "5": node("BetaSamplingScheduler", model=["2", 0], steps=24, alpha=0.6, beta=0.6),
            "6": node("KSamplerSelect", sampler_name="euler"),
            "7": node("RandomNoise", noise_seed=42),
            "8": node("EmptySD3LatentImage", width=1024, height=1024),
            "9": node("SamplerCustomAdvanced", guider=["4", 0], sigmas=["5", 0], sampler=["6", 0],
                      noise=["7", 0], latent_image=["8", 0]),
            "10": node("Image Saver", images=["9", 0]),
        }
        parsed = server.parse_comfy_prompt(flux)
        self.assertEqual(parsed["model"], "svdq-int4-flux.1-dev")
        self.assertEqual(parsed["loras"], ["detail.safetensors (0.6)"])
        self.assertIn("cinematic neon rain", parsed["positive"])
        self.assertIn("cyberpunk street", parsed["positive"])
        self.assertEqual(parsed["guidance"], 3.5)
        self.assertEqual(parsed["scheduler"], "BetaSamplingScheduler")
        self.assertEqual(parsed["steps"], 24)
        self.assertEqual(parsed["seed"], 42)

        sdxl = {
            "1": node("CheckpointLoaderSimple", ckpt_name="sdxl.safetensors"),
            "2": node("CLIPTextEncodeSDXL", text_g="wide landscape", text_l="crisp detail"),
            "3": node("CLIPTextEncodeSDXL", text_g="same text", text_l="same text"),
            "4": node("KSampler", model=["1", 0], positive=["2", 0], negative=["3", 0], steps=20),
            "5": node("SaveImage", images=["4", 0]),
        }
        parsed_xl = server.parse_comfy_prompt(sdxl)
        self.assertIn("wide landscape", parsed_xl["positive"])
        self.assertIn("crisp detail", parsed_xl["positive"])
        self.assertEqual(parsed_xl["negative"], "same text")

    def test_multipass_stage_prompts_video_index_meta_batch_and_search_exclude(self):
        import os
        import tempfile
        from pathlib import Path
        from unittest.mock import patch

        graph = {
            "1": node("UNETLoader", unet_name="moss_stage1.safetensors"),
            "2": node("UNETLoader", unet_name="krea2_stage2.safetensors"),
            "3": node("LoraLoader", model=["2", 0], lora_name="cinematic_soft.safetensors", strength_model=0.4),
            "4": node("CLIPTextEncode", text="stage1 anime girl by ocean"),
            "5": node("CLIPTextEncode", text="stage2 painterly rim light"),
            "6": node("EmptyLatentImage", width=1536, height=864),
            "7": node("KSampler", model=["1", 0], positive=["4", 0], latent_image=["6", 0], steps=20, seed=11),
            "8": node("KSampler", model=["3", 0], positive=["5", 0], latent_image=["7", 0], steps=12, seed=22),
            "9": node("SaveImage", images=["8", 0]),
        }
        parsed = server.parse_comfy_prompt(graph)
        self.assertEqual(len(parsed["models"]), 2)
        self.assertEqual(parsed["positive"], "stage1 anime girl by ocean")
        self.assertEqual(parsed["models"][1].get("positive"), "stage2 painterly rim light")

        with tempfile.TemporaryDirectory() as tmp:
            gallery = Path(tmp).resolve()
            clip = gallery / "clip.mp4"
            clip.write_bytes(b"\x00\x00\x00\x18ftypmp42")
            st = os.stat(clip)
            with patch.object(server, "video_meta", return_value={"prompt": json.dumps(graph)}):
                entry = server._index_entry(clip, st)
            self.assertIn("stage1 anime girl", entry["pos"])
            self.assertIn("stage2 painterly rim light", entry["pos"])
            self.assertIn("cinematic_soft.safetensors", entry["loras"])

            idx_map = {str(clip): entry}
            with patch.multiple(
                server,
                STATE=dict(server.STATE, root=str(gallery)),
                IDX=dict(server.IDX, root=str(gallery), map=idx_map),
                dims_of=lambda *_a, **_k: (1536, 864),
                load_favs=lambda: {}, load_marks=lambda: {}, load_recent=lambda: [],
                hidden_snapshot=lambda *_: set(), load_tags=lambda: {},
                nsfw_ctx=lambda: None, nsfw_fields=lambda *_: ("unknown", -1),
                log=lambda *_: None,
            ):
                mb = server.meta_batch([str(clip)])
                self.assertEqual(mb[str(clip)]["loras"], ["cinematic_soft.safetensors"])
                hit = server.search_index("painterly -forbidden")
                self.assertEqual([r["path"] for r in hit["results"]], [str(clip)])
                excluded = server.search_index("painterly -ocean")
                self.assertEqual(excluded["results"], [])
