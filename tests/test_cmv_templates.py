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
