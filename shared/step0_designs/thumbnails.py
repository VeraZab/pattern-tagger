"""Turn synthetic tiles into thumbnails shaped like the benchmark's real ones.

The real designs exist only as Spoonflower's 294 x 294 px thumbnails, which show
a crop of the design at print scale, not one whole repeat. Each synthetic tile
already draws its recorded scale (small, medium, large) into the tile, so the
crop is a share of the tile's width, set by eye so the features that define the
pattern stay visible (an ikat's feathered edges, a woven or painted texture)
while the crop still gives a sense of the repeat. Textures are cropped closer,
since the texture itself is the feature. The crop is then shrunk to 294 px.

    python -m shared.step0_designs.thumbnails data/synthetic/images data/synthetic/images_294
"""

import argparse
import json
import shutil
from pathlib import Path

from PIL import Image

THUMB = 294
CROP_SHARE = {"small": 0.75, "medium": 0.6, "large": 0.5}
TEXTURE_SHARE = 0.4  # textures with a scale: show the weave, grain or brushwork
SOLID_SHARE = 1.0  # plain solids have no scale and nothing to zoom into


def crop_share(meta: dict) -> float:
    scale = meta.get("scale") or ""
    if not scale:
        return SOLID_SHARE
    if meta.get("pattern_type") == "textures":
        return TEXTURE_SHARE
    return CROP_SHARE[scale]


def thumbnail(tile: Image.Image, share: float) -> Image.Image:
    side = round(tile.width * share)
    return tile.crop((0, 0, side, side)).resize((THUMB, THUMB), Image.LANCZOS)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("dst", type=Path)
    args = ap.parse_args()
    count = 0
    for png in sorted(args.src.glob("*/*.png")):
        meta_path = png.with_suffix(".json")
        share = crop_share(json.loads(meta_path.read_text()))
        out = args.dst / png.parent.name / png.name
        out.parent.mkdir(parents=True, exist_ok=True)
        thumbnail(Image.open(png).convert("RGB"), share).save(out)
        shutil.copy(meta_path, out.with_suffix(".json"))
        count += 1
    print(f"{count} thumbnails written to {args.dst}")


if __name__ == "__main__":
    main()
