"""Generate one synthetic design for one grid slot, check its seams, and save it.

    python -m shared.step0_designs.generate_image 29
    python -m shared.step0_designs.generate_image 29 --model nano-banana-2 --same-prompt-as 29
                                     # another model, the exact prompt the accepted image used

Where things go, under data/synthetic/:
  images/<pattern type>/<slot>.png   the synthetic set the tagger runs on (default model
                                     and template), with <slot>.json next to it: slot values,
                                     filled prompt, model, settings, template version,
                                     bestseller search, seam scores and a timestamp
  model_tests/<slot>_<variant>.*     the same slot from another model or template, kept
                                     for comparison, not part of the set
  previews/<name>_2x2.png            each tile repeated 2 x 2, to look for seams
  attempts.jsonl                     every generation, one line each, with the accept or
                                     reject decision and its reason (see review_image.py)
  rejected/                          slot images that were rejected, kept for the record

A slot that already has an image in images/ is not regenerated until that image
is reviewed: rejecting it moves it to rejected/.

Seam score: the mean color difference across each wrap-around edge (left vs right,
top vs bottom), divided by the image's typical difference between neighboring
pixels. About 1 means the seam is as smooth as the rest of the image; well above
1 means a visible seam.
"""

import argparse
import base64
import io
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import requests
from dotenv import load_dotenv
from PIL import Image

from shared.step0_designs.image_prompts import PROMPTS, TEMPLATE_VERSION, fill, grid, with_bestsellers

ATTEMPTS = Path(__file__).parents[2] / "data" / "synthetic" / "attempts.jsonl"

ROOT = Path(__file__).parents[2]
MODELS = {
    "nano-banana-2": ("fal-ai/nano-banana-2", {"aspect_ratio": "1:1", "resolution": "1K", "num_images": 1, "output_format": "png"}),
    "nano-banana-3": ("google/nano-banana-3", {"aspect_ratio": "1:1", "resolution": "1K", "num_images": 1, "output_format": "png",
                                               # off: the bestseller lookup is ours and on record, not hidden in the model
                                               "enable_web_search": False, "enable_image_search": False}),
    "gpt-image-2": ("openai/gpt-image-2", {"image_size": {"width": 1024, "height": 1024}, "quality": "medium",  # high is slower and pricier; not needed for tagging
                                           "num_images": 1, "output_format": "png"}),
}
DEFAULT_MODEL = "gpt-image-2"  # chosen in the pilot: follows style better, cleaner seams, not the tagger's family
SEAM_LIMIT = 2.0  # above this, call the seam visible


def seam_scores(img: Image.Image) -> dict:
    a = np.asarray(img.convert("RGB"), dtype=float)
    typical = (np.abs(np.diff(a, axis=1)).mean() + np.abs(np.diff(a, axis=0)).mean()) / 2 or 1.0
    left_right = np.abs(a[:, 0] - a[:, -1]).mean() / typical
    top_bottom = np.abs(a[0] - a[-1]).mean() / typical
    return {"left_right": round(float(left_right), 2), "top_bottom": round(float(top_bottom), 2)}


def repeat_2x2(img: Image.Image) -> Image.Image:
    w, h = img.size
    out = Image.new("RGB", (w * 2, h * 2))
    for x in (0, w):
        for y in (0, h):
            out.paste(img, (x, y))
    return out


def generate(prompt: str, endpoint: str, settings: dict) -> tuple[Image.Image, dict]:
    load_dotenv(ROOT / ".env")
    r = requests.post(
        f"https://fal.run/{endpoint}",
        headers={"Authorization": f"Key {os.environ['FAL_KEY']}"},
        json={"prompt": prompt, **settings},
        timeout=600,
    )
    r.raise_for_status()
    body = r.json()
    url = body["images"][0]["url"]
    if url.startswith("data:"):
        data = base64.b64decode(url.split(",", 1)[1])
    else:
        data = requests.get(url, timeout=120).content
    meta = {k: v for k, v in body.items() if k != "images"}
    return Image.open(io.BytesIO(data)), meta


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("slot", type=int)
    p.add_argument("--template", default=TEMPLATE_VERSION, help="prompt template version, e.g. image_v2")
    p.add_argument("--model", default=DEFAULT_MODEL, choices=sorted(MODELS))
    p.add_argument("--same-prompt-as", help="reuse the exact prompt saved with this earlier image, e.g. 29")
    args = p.parse_args()

    cell = with_bestsellers(grid())[args.slot - 1]
    synthetic = ROOT / "data" / "synthetic"
    if args.same_prompt_as:
        source = int(args.same_prompt_as)
        earlier = json.loads((synthetic / "images" / grid()[source - 1]["pattern_type"] / f"{source}.json").read_text())
        prompt, args.template = earlier["prompt"], earlier["template_version"]
    else:
        prompt = fill(cell, args.template)
    name = str(args.slot) if args.template == TEMPLATE_VERSION else f"{args.slot}_{args.template}"
    if args.model != DEFAULT_MODEL:
        name += f"_{args.model}"
    endpoint, settings = MODELS[args.model]
    out = synthetic / ("images" / Path(cell["pattern_type"]) if name == str(args.slot) else Path("model_tests"))
    previews = synthetic / "previews"
    previews.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{name}.png").exists():
        sys.exit(f"{out / name}.png already exists: review it first "
                 f"(python -m shared.step0_designs.review_image {name} accept|reject \"reason\")")

    img, response_meta = generate(prompt, endpoint, settings)
    img.save(out / f"{name}.png")
    repeat_2x2(img).save(previews / f"{name}_2x2.png")
    seams = seam_scores(img)
    record = {
        "slot": args.slot,
        "pattern_type": cell["pattern_type"],
        "style": cell["style"],
        "audience": cell["audience"],
        "kind": cell["kind"],
        "typicality": cell["typicality"],
        "palette": cell["palette"],
        "scale": cell["scale"],
        "occasion": cell["occasion"],
        "bestseller_search": cell.get("bestseller_search"),
        "motifs": cell.get("motifs") if "{motifs}" in (PROMPTS / f"{args.template}.txt").read_text() else None,
        "template_version": args.template,
        "prompt": prompt,
        "model": endpoint,
        "settings": settings,
        "same_prompt_as": args.same_prompt_as,
        "size": list(img.size),
        "seams": seams,
        "seamless": bool(max(seams.values()) <= SEAM_LIMIT),
        "response": response_meta,
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (out / f"{name}.json").write_text(json.dumps(record, indent=2) + "\n")
    with ATTEMPTS.open("a") as f:
        f.write(json.dumps({"name": name, "slot": args.slot, "model": endpoint,
                            "template_version": args.template, "image": str((out / f"{name}.png").relative_to(ROOT)),
                            "created": record["created"], "decision": None, "reason": None}) + "\n")
    print(json.dumps({k: record[k] for k in ("slot", "size", "seams", "seamless")}))
    print(out / f"{name}.png")


if __name__ == "__main__":
    sys.exit(main())
