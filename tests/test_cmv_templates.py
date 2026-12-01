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
