import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import server


class TemplateBehavior(unittest.TestCase):
    def setUp(self):
        self.sampler = {"id": 1, "type": "KSampler",
                        "widgets_values": [99, "fixed", 15, 5, "euler", "normal", 1]}
        self.clip = {"id": 2, "type": "CLIPTextEncode", "widgets_values": ["old prompt"]}

    def test_template_application_skips_non_node_values(self):
        template = {"nodes": [None, 13, [], self.sampler, "ignored", self.clip]}
        report = server._apply_parsed(template, {"seed": 321})
        self.assertEqual(self.sampler["widgets_values"][0], 321)
        self.assertIn("Seed", report["applied"])

    def test_integer_output_is_truncated_before_the_next_expression_and_template_write(self):
        graph = {
            "a": {"class_type": "ComfyMathExpression", "inputs": {"expression": "41 / 2"}},
            "b": {"class_type": "ComfyMathExpression",
                  "inputs": {"expression": "a * 2", "values.a": ["a", 1]}},
            "sample": {"class_type": "KSampler", "inputs": {"steps": ["b", 1]}},
        }
        parsed = server.parse_comfy_prompt(graph)
        self.assertEqual(parsed["steps"], 40)
        receipt = server._apply_parsed({"nodes": [self.sampler]}, parsed)
        self.assertEqual(self.sampler["widgets_values"][2], 40)
        self.assertEqual(receipt, {"applied": ["步数"], "skipped": []})

    def test_invalid_steps_are_reported_without_writing_over_old_steps(self):
        report = server._apply_parsed({"nodes": [self.sampler]}, {"steps": "abc"})
        self.assertEqual(self.sampler["widgets_values"][2], 15)
        self.assertTrue(any(item["name"] == "步数" and "abc" in item["why"]
                            for item in report["skipped"]))

    def test_malformed_templates_do_not_hide_compatible_templates(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            files = {"mixed.json": {"nodes": [None, 13, [], self.sampler, self.clip]},
                     "bad.json": {"nodes": {"not": "a list"}}, "null.json": None}
            for name, data in files.items():
                (root / name).write_text(json.dumps(data), encoding="utf-8")
            with patch.object(server, "comfy_workflows_dir", return_value=root):
                result = {item["id"]: item["compatible"] for item in server.list_templates()}
        self.assertEqual(result, {"bad.json": False, "mixed.json": True, "null.json": False})

    def _linked_sampler(self, node_id, seed_source, steps_source=None):
        """KSampler（seed 被连线），links 指向给定的值节点。"""
        inputs = [{"name": "seed", "link": node_id * 10}]
        links = [[node_id * 10, seed_source["id"], 0, node_id, 0, "INT"]]
        if steps_source is not None:
            inputs.append({"name": "steps", "link": node_id * 10 + 1})
            links.append([node_id * 10 + 1, steps_source["id"], 0, node_id, 2, "INT"])
        return ({"id": node_id, "type": "KSampler", "inputs": inputs,
                 "widgets_values": [99, "fixed", 15, 5, "euler", "normal", 1]}, links)

    def test_linked_seed_is_written_to_the_value_node_behind_the_link(self):
        source = {"id": 11, "type": "Seed (rgthree)", "widgets_values": [1, "", "", ""]}
        sampler, links = self._linked_sampler(10, source)
        template = {"nodes": [sampler, source], "links": links}
        report = server._apply_parsed(template, {"seed": 321})
        # 连线压过 widget：种子必须写到上游值节点，采样节点上的旧值一字不动
        self.assertEqual(source["widgets_values"][0], 321)
        self.assertEqual(sampler["widgets_values"][0], 99)
        self.assertIn("Seed", report["applied"])

    def test_shared_value_node_refuses_two_different_stage_values(self):
        seed = {"id": 11, "type": "PrimitiveInt", "widgets_values": [5, "fixed"]}
        steps = {"id": 12, "type": "PrimitiveInt", "widgets_values": [20, "fixed"]}
        s1, l1 = self._linked_sampler(1, seed, steps)
        s2, l2 = self._linked_sampler(2, seed, steps)
        # 采样器之间连一条 latent，让阶段顺序唯一（1 → 2）
        links = l1 + l2 + [[99, 1, 0, 2, 3, "LATENT"]]
        parsed = {"models": [{"seed": 111, "steps": 30}, {"seed": 111, "steps": 15}]}
        report = server._apply_parsed({"nodes": [s1, s2, seed, steps], "links": links}, parsed)
        # seed 两段一致 ⇒ 写；steps 两段不同而共用一个节点 ⇒ 两段都不写
        self.assertEqual(seed["widgets_values"][0], 111)
        self.assertEqual(steps["widgets_values"][0], 20)
        reasons = [item for item in report["skipped"] if item["name"].endswith("步数")]
        self.assertEqual(len(reasons), 2)
        self.assertTrue(all("共用同一个值节点" in item["why"] for item in reasons))

    def test_linked_enum_without_a_writable_source_is_reported(self):
        sampler = {"id": 1, "type": "KSampler",
                   "inputs": [{"name": "scheduler", "link": 5}],
                   "widgets_values": [99, "fixed", 15, 5, "euler", "normal", 1]}
        combo = {"id": 9, "type": "CR String To Combo", "widgets_values": []}
        report = server._apply_parsed(
            {"nodes": [sampler, combo], "links": [[5, 9, 0, 1, 5, "STRING"]]},
            {"scheduler": "karras"})
        self.assertEqual(sampler["widgets_values"][5], "normal")
        self.assertTrue(any(item["name"] == "调度器" and "可回写" in item["why"]
                            for item in report["skipped"]))

    def test_invalid_links_are_rejected_by_template_list_and_export(self):
        template = {"nodes": [self.sampler, self.clip], "links": 7}
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "broken.json").write_text(json.dumps(template), encoding="utf-8")
            (root / "older.json").write_text(json.dumps(dict(template, links=None)),
                                             encoding="utf-8")
            with patch.object(server, "comfy_workflows_dir", return_value=root), \
                    patch.object(server, "png_meta", return_value={"parameters": "placeholder"}), \
                    patch.object(server, "parse_meta", return_value={"seed": 321}):
                compatibility = {item["id"]: item["compatible"] for item in server.list_templates()}
                broken = server.export_workflow(root / "sample.png", "broken.json")
                older = server.export_workflow(root / "sample.png", "older.json")
        self.assertEqual(compatibility, {"broken.json": False, "older.json": True})
        self.assertFalse(broken["ok"])
        self.assertIn("连线格式无效", broken["error"])
        self.assertTrue(older["ok"])

    def test_malformed_node_fields_are_rejected_by_template_list_and_export(self):
        templates = {
            "inputs.json": [dict(self.sampler, inputs=123), self.clip],
            "title.json": [self.sampler, dict(self.clip, title=123)],
            "type.json": [self.sampler, self.clip, {"type": 123}],
            "pin.json": [dict(self.sampler, inputs=[{"name": [], "link": 1}]), self.clip],
        }
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, nodes in templates.items():
                (root / name).write_text(json.dumps({"nodes": nodes}), encoding="utf-8")
            with patch.object(server, "comfy_workflows_dir", return_value=root), \
                    patch.object(server, "png_meta", return_value={"parameters": "placeholder"}):
                compatibility = {item["id"]: item["compatible"] for item in server.list_templates()}
                self.assertEqual(compatibility, dict.fromkeys(templates, False))
                for name in templates:
                    with self.subTest(template=name):
                        result = server.export_workflow(root / "sample.png", name)
                        self.assertFalse(result["ok"])
                        self.assertIn("节点或连线格式无效", result["error"])

    def test_sampler_object_does_not_count_as_a_sampling_stage(self):
        sampler_object = {"id": 3, "type": "SamplerDPMPP_2M_SDE", "inputs": [],
                          "outputs": [{"name": "SAMPLER", "type": "SAMPLER"}]}
        template = {"nodes": [sampler_object, self.sampler, self.clip]}
        receipt = server._apply_parsed(template, {"seed": 321})
        self.assertEqual(self.sampler["widgets_values"][0], 321)
        self.assertIn("Seed", receipt["applied"])

    def test_minimax_av_latent_sampler_keeps_its_stage_without_writable_widgets(self):
        for kind in ("MiniMaxH3MultiRateSamplerEXPT8", "MiniMaxH3DualClockSamplerT8"):
            with self.subTest(kind=kind):
                first = dict(self.sampler, widgets_values=self.sampler["widgets_values"].copy())
                last = dict(self.sampler, id=3, widgets_values=self.sampler["widgets_values"].copy())
                minimax = {"id": 2, "type": kind,
                           "inputs": [{"name": "model"}, {"name": "av_latent"}]}
                sampler_object = {"id": 4, "type": "SamplerEulerAncestral",
                                  "inputs": [{"name": "eta"}, {"name": "s_noise"}]}
                template = {
                    "nodes": [last, sampler_object, minimax, first],
                    "links": [[1, 1, 0, 2, 1, "LATENT"], [2, 2, 0, 3, 1, "LATENT"]],
                }
                parsed = {"models": [{"seed": 111}, {"seed": 222}, {"seed": 333}]}

                receipt = server._apply_parsed(template, parsed)

                self.assertEqual(first["widgets_values"][0], 111)
                self.assertEqual(last["widgets_values"][0], 333)
                self.assertEqual(receipt["skipped"], [
                    {"name": "第 2 段Seed", "why": "模板采样节点没有可写的对应参数位"},
                ])

    def test_output_size_follows_color_match_target_instead_of_reference(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}

        nodes = {
            "1": node("CheckpointLoaderSimple", ckpt_name="base.safetensors"),
            "2": node("EmptyLatentImage", width=1080, height=1920),
            "3": node("KSampler", model=["1", 0], latent_image=["2", 0], steps=20),
            "4": node("LatentUpscaleBy", samples=["3", 0], scale_by=1.5),
            "5": node("VAEDecode", samples=["4", 0], vae=["1", 2]),
            "6": node("ImageScale", image=["5", 0], width=640, height=640),
            "8": node("SaveImage", images=["7", 0]),
        }
        for kind in ("ColorMatchV2", "easy imageColorMatch"):
            for alternate_input in ({}, {"image": ["6", 0]}):
                with self.subTest(kind=kind, alternate_input=alternate_input):
                    nodes["7"] = node(kind, image_target=["5", 0], image_ref=["6", 0],
                                      **alternate_input)
                    parsed = server.parse_comfy_prompt(nodes)
                    self.assertEqual(parsed.get("size"), "1080 x 1920")
                    self.assertEqual(parsed.get("size_out"), "1620 x 2880")

    def test_two_sampling_stages_each_keep_their_own_dimensions(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}

        def sampler(latent, seed):
            return node("KSampler", model=["1", 0], latent_image=[latent, 0],
                        seed=seed, steps=20, cfg=7, sampler_name="euler")

        parsed = server.parse_comfy_prompt({
            "1": node("CheckpointLoaderSimple", ckpt_name="base.safetensors"),
            "2": sampler("3", 222),
            "3": node("LatentUpscale", samples=["5", 0], width=1024, height=1024),
            "4": node("EmptyLatentImage", width=512, height=512),
            "5": sampler("4", 111),
        })
        stages = [(item["seed"], item["w"], item["h"]) for item in parsed["models"]]
        self.assertEqual(stages, [(111, 512, 512), (222, 1024, 1024)])

    def test_stage_size_ignores_controlnet_branch_regardless_of_node_order(self):
        def node(kind, **inputs):
            return {"class_type": kind, "inputs": inputs}

        sampler = {"model": ["1", 0], "steps": 20, "cfg": 7, "sampler_name": "euler"}
        nodes = {
            "1": node("CheckpointLoaderSimple", ckpt_name="base.safetensors"),
            "2": node("EmptyLatentImage", width=512, height=512),
            "3": node("KSampler", **sampler, seed=111, latent_image=["2", 0]),
            "4": node("LatentUpscale", samples=["3", 0], width=1024, height=1024),
            "5": node("VAEDecode", samples=["3", 0], vae=["1", 2]),
            "6": node("ControlNetApplyAdvanced", image=["8", 0]),
            "7": node("KSampler", **sampler, seed=222, latent_image=["4", 0], positive=["6", 0]),
            "8": node("ImageScale", image=["5", 0], width=768, height=768),
        }
        for order in (list(nodes), list(reversed(nodes))):
            with self.subTest(order=order):
                parsed = server.parse_comfy_prompt({key: nodes[key] for key in order})
                stages = [(stage["seed"], stage["w"], stage["h"]) for stage in parsed["models"]]
                self.assertEqual(stages, [(111, 512, 512), (222, 1024, 1024)])
                self.assertEqual(parsed["size_out"], "1024 x 1024")

        nodes.update({
            "9": node("VAEDecode", samples=["7", 0], vae=["1", 2]),
            "10": node("ImageScale", image=["9", 0], width=1536, height=1536),
            "11": node("SaveImage", images=["10", 0]),
            "12": node("ImageScale", image=["9", 0], width=768, height=768),
            "13": node("PreviewImage", images=["12", 0]),
        })
        for order in (list(nodes), list(reversed(nodes))):
            with self.subTest(saved_output=True, order=order):
                parsed = server.parse_comfy_prompt({key: nodes[key] for key in order})
                self.assertEqual(parsed["size_out"], "1536 x 1536")
