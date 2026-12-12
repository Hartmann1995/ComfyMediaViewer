"""P2-10 至 13。生成原生 PNG 文本块，核对详情、索引及模板。"""
import json

from PIL import Image
from PIL.PngImagePlugin import PngInfo


def node(kind, **inputs):
    return {"class_type": kind, "inputs": inputs}


def graph():
    return {
        "model": node("CheckpointLoaderSimple", ckpt_name="base.safetensors"),
        "pos": node("CLIPTextEncode", text="sunny sky", clip=["model", 1]),
        "neg": node("CLIPTextEncode", text="blurry", clip=["model", 1]),
        "z": node("EmptyLatentImage", width=512, height=512, batch_size=1),
        "k": node("KSampler", model=["model", 0], positive=["pos", 0], negative=["neg", 0],
                  latent_image=["z", 0], steps=30, seed=123, cfg=7,
                  sampler_name="euler", scheduler="normal", denoise=1),
        "vae": node("VAEDecode", samples=["k", 0], vae=["model", 2]),
        "save": node("SaveImage", images=["vae", 0]),
    }


def read(s, root, g, name, size=512):
    path = root / (name + ".png")
    info = PngInfo()
    info.add_text("prompt", json.dumps(g))
    Image.new("RGB", (size, size), "blue").save(path, pnginfo=info)
    meta = s.png_meta(path)
    if not meta.get("prompt"):
        raise RuntimeError("PNG 中的 prompt 未读到")
    return s.parse_meta(meta), s._index_entry(path, path.stat())


def run(s, root, case):
    g = graph()
    if case == "model_switch":
        wrong = []
        for kind in ("PrimitiveBoolean", "BOOLConstant", "easy boolean"):
            g.update(flag=node(kind, value=True),
                     unused=node("CheckpointLoaderSimple", ckpt_name="unused.safetensors"),
                     off=node("LoraLoaderModelOnly", model=["unused", 0],
                              lora_name="off.safetensors", strength_model=.7),
                     switch=node("ComfySwitchNode", switch=["flag", 0],
                                 on_false=["off", 0], on_true=["model", 0]))
            g["k"]["inputs"]["model"] = ["switch", 0]
            parsed, entry = read(s, root, g, kind)
            if any(r.get("model") != "base.safetensors" or r.get("loras") for r in (parsed, entry)):
                wrong.append(f"{kind} → {entry.get('model')} / {entry.get('loras')}")
        if wrong:
            raise AssertionError("开关选错模型或 LoRA，" + "，".join(wrong))

    elif case == "integer_steps":
        g.update(half=node("ComfyMathExpression", expression="41/2"),
                 double=node("ComfyMathExpression", expression="a*2", **{"values.a": ["half", 1]}))
        g["k"]["inputs"]["steps"] = ["double", 1]
        parsed, _ = read(s, root, g, case)
        sampler = {"id": 1, "type": "KSampler", "widgets_values": [1, "fixed", 15, 5, "euler", "normal", 1]}
        report = s._apply_parsed({"nodes": [sampler]}, parsed)
        value = sampler["widgets_values"][2]
        if parsed.get("steps") != 40 or value != 40 or "步数" not in report.get("applied", []):
            raise AssertionError(f"应为 40 步，实际详情 {parsed.get('steps')}，模板 {value}")

    elif case == "prompt_switch":
        g["switch"] = node("ComfySwitchNode", switch=True, on_true=["pos", 0], on_false=["neg", 0])
        g["k"]["inputs"]["positive"] = ["switch", 0]
        parsed, entry = read(s, root, g, case)
        actual = (parsed.get("positive"), parsed.get("negative"), entry.get("pos"), entry.get("neg"))
        if actual != ("sunny sky", "blurry") * 2:
            raise AssertionError(f"正向应仅有 sunny sky，实际详情与索引 {actual!r}")

    elif case == "scale_output":
        g["scale"] = node("ImageScale", image=["vae", 0], upscale_method="lanczos", width=0,
                          height=2048, crop="disabled")
        g["by"] = node("ImageScaleBy", image=["scale", 0], upscale_method="lanczos", scale_by=.5)
        g["save"]["inputs"]["images"] = ["by", 0]
        parsed, _ = read(s, root, g, case, 1024)
        size = str(parsed.get("size_out"))
        if size.lower().replace(" ", "").replace("×", "x") != "1024x1024":
            raise AssertionError(f"单边自动缩放后应为 1024×1024，实际 {size}")
    else:
        raise ValueError(case)
