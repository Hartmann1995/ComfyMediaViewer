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
