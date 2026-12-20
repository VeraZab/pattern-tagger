"""Fills the image prompt template (prompts/image_v3.txt) for every cell of the
synthetic design grid: 5 pattern types x 6 Spoonflower styles x 2 slots = 60.
The 2 slots are the 2 audiences (fabric for makers, wallpaper for interiors),
except where a cell barely exists in real shops: holiday designs are all fabric
(people don't wallpaper for a season), and plain solids are fabric only (people
paint a solid wall). So 36 makers and 24 interiors.

Every line of the prompt has exactly one source, so lines never contradict:
- from the grid: audience, style, pattern type, kind, typicality (and the
  holiday occasion);
- from the slot's Spoonflower best-selling search, when it has one: look,
  motif, colors and scale;
- otherwise defaults below: a generic look per style, palettes that fit the
  style, a scale per audience, and no motif line. What to draw is left to the
model (only holidays name the occasion). A template line whose
slot is empty (the occasion outside holidays; look and scale for a plain solid) is dropped.

    python -m shared.step0_designs.image_prompts           # print all 60 prompts
    python -m shared.step0_designs.image_prompts 7         # print one, by grid number
    python -m shared.step0_designs.image_prompts 7 image_v2  # with another template version
"""

import json
import sys
from pathlib import Path

PROMPTS = Path(__file__).parent / "prompts"
TEMPLATE_VERSION = "image_v3"  # default. v2 = v1 plus the bestsellers' most popular motif family;
# v3 = v2 plus less-typical slots (typical slots get exactly v2's text)

# Per-slot look, motif, colors and scale from a Spoonflower best-selling search for
# that slot (git-ignored notes). They replace the defaults below; never mixed with them.
BESTSELLERS = Path(__file__).parents[2] / "data" / "bestsellers" / "slots.json"

STYLES = ("minimal", "classic", "whimsical", "maximal", "modern", "earthy")
AUDIENCES = ("makers", "interiors")
PATTERN_TYPES = ("florals", "geometric", "kids", "holiday", "textures")

AUDIENCE_SLOTS = {
    "makers": {
        "buyer": "fabric",
        "buyers": "quilters, sewists and small maker businesses",
        "industry": "quilting and sewing fabric",
    },
    "interiors": {
        "buyer": "wallpaper",
        "buyers": "interior designers decorating homes and commercial spaces",
        "industry": "interior design and wallpaper",
    },
}

# Default look when a slot has no bestseller lookup. Spoonflower's style words are
# vague to an image model, so each gets a visual meaning.
STYLE_LOOK = {
    "minimal": "few elements, generous empty space, a restrained palette and clean simple shapes",
    "classic": "timeless traditional motifs and layouts, refined and balanced, like heritage textiles",
    "whimsical": "playful, cute and light-hearted, with a hand-drawn, storybook feel",
    "maximal": "dense, layered and richly colored, with the whole surface busy and bold",
    "modern": "contemporary, bold flat shapes and crisp graphic lines",
    "earthy": "organic shapes, natural textures and a grounded, handmade feel",
}

# Palettes that fit each style, rotated within the style so colors never fight it.
STYLE_PALETTES = {
    "minimal": ("muted neutrals: cream, oatmeal, warm grey", "black and white", "soft sage and cream"),
    "classic": ("blue and white", "navy, burgundy and cream", "soft rose, sage and ivory"),
    "whimsical": ("soft pastels: blush, mint, butter yellow", "bright primaries", "peach, coral and teal"),
    "maximal": ("jewel tones: emerald, sapphire, ruby", "saturated brights", "rich colors on a dark ground"),
    "modern": ("black and white with one bright accent", "bold brights", "terracotta, mustard and navy"),
    "earthy": ("terracotta, ochre and rust", "olive, sage and sand", "warm browns and cream"),
}

PATTERN_NAMES = {
    "florals": "floral design",
    "geometric": "geometric design",
    "kids": "kids and novelty design",
    "holiday": "holiday design",
    "textures": "textured blender",
}

# Blender is a makers' (fabric) word; a textures design for interiors is a textured wallpaper.
INTERIORS_TEXTURES = ("textured wallpaper", "textures: a low-contrast, tonal surface that reads as one calm texture on the wall")

PATTERN_DESCRIPTIONS = {
    "florals": "florals: flowers and botanicals",
    "geometric": "geometric: shapes and lines",
    "kids": "kids and novelty: motifs and characters",
    "holiday": "holiday: a seasonal or occasion design",
    "textures": "textures and blenders: a low-contrast basic that coordinates with busier prints",
}

# The model chooses what to draw; only holidays name the occasion, rotated.
HOLIDAYS = ("Christmas", "Halloween", "Easter", "Valentine's Day", "fall harvest", "Christmas")

KIND_TEXT = {
    "motif": "motif: recognizable drawn things",
    "abstract": "abstract: shapes, lines or marks, nothing recognizable",
    "solid": "plain solid: one flat color, nothing drawn and no texture",
}

# Fabric for makers tends smaller, wallpaper larger.
SCALES = {"makers": ("small (ditsy)", "medium"), "interiors": ("medium", "large")}

# 10 of the 60 (17%) ask for a less common but still sellable design instead of the most
# typical one, so the set isn't only easy, mainstream designs. Chosen before any tagging:
# 2 per pattern type (one per audience, both fabric for holidays), 1 or 2 per style, never a pilot slot
# (22, 29, 40, 49, 59) or a plain solid. Their motif is one that shows on the
# best-selling page, but less often than the top one.
LESS_TYPICAL = {7, 12, 16, 17, 25, 32, 45, 48, 51, 54}

TYPICALITY_TEXT = {
    "typical": {
        "goal": "one bestseller",
        "pick": "the most typical, most loved",
        "appeal": "with the widest appeal",
        "motif_label": "Popular motifs in this category's bestsellers right now",
    },
    "less typical": {
        "goal": "one steady seller",
        "pick": "a less common",
        "appeal": "loved by a narrower group of buyers",
        "motif_label": "A motif that sells in this category, but less often than the top ones",
    },
}

SOLID_CELLS = {("textures", "minimal", "makers"), ("textures", "modern", "makers")}  # 2 solids, fabric only
FABRIC_ONLY = {"holiday"}  # both slots of every style are fabric


def audience_for(pattern_type: str, a: int) -> str:
    return "makers" if pattern_type in FABRIC_ONLY else AUDIENCES[a]


def kind_for(pattern_type: str, style: str, audience: str, a: int) -> str:
    if (pattern_type, style, audience) in SOLID_CELLS:
        return "solid"
    if pattern_type in ("geometric", "textures"):
        return "abstract"
    if pattern_type == "holiday":
        # One abstract and one motif per style, swapping slots every other style.
        return "abstract" if a == STYLES.index(style) % 2 else "motif"
    return "motif"


def grid() -> list[dict]:
    """The 60 cells, each with its slot values."""
    cells = []
    for t, pattern_type in enumerate(PATTERN_TYPES):
        for s, style in enumerate(STYLES):
            for a in range(len(AUDIENCES)):
                audience = audience_for(pattern_type, a)
                kind = kind_for(pattern_type, style, audience, a)
                palette = STYLE_PALETTES[style][(t + a) % 3]
                if kind == "solid":
                    slots = {
                        "design_name": "plain solid color",
                        "pattern_type_text": "a plain solid, a single flat color",
                        "style_look": "",
                        "occasion": "",
                        "palette": f"one color only, from this family: {palette}",
                        "scale": "",
                    }
                else:
                    occasion = HOLIDAYS[s] if pattern_type == "holiday" else ""
                    if occasion:
                        palette = f"the holiday's own colors, in a {style} take"
                    name, text = PATTERN_NAMES[pattern_type], PATTERN_DESCRIPTIONS[pattern_type]
                    if pattern_type == "textures" and audience == "interiors":
                        name, text = INTERIORS_TEXTURES
                    slots = {
                        "design_name": name,
                        "pattern_type_text": text,
                        "style_look": STYLE_LOOK[style],
                        "occasion": occasion,
                        "palette": palette,
                        "scale": "small, low contrast" if pattern_type == "textures" else SCALES[audience][s % 2],
                    }
                number = len(cells) + 1
                typicality = "less typical" if number in LESS_TYPICAL else "typical"
                cells.append({
                    "number": number,
                    "pattern_type": pattern_type,
                    "style": style,
                    "audience": audience,
                    "kind": kind,
                    "typicality": typicality,
                    **AUDIENCE_SLOTS[audience],
                    **TYPICALITY_TEXT[typicality],
                    "kind_text": KIND_TEXT[kind],
                    **slots,
                })
    return cells


def with_bestsellers(cells: list[dict]) -> list[dict]:
    looked_up = json.loads(BESTSELLERS.read_text()) if BESTSELLERS.exists() else {}
    for c in cells:
        found = looked_up.get(str(c["number"]))
        if found and c["kind"] != "solid":
            c.update(style_look=found["look"], motifs=found["motifs"], palette=found["palette"],
                     scale=found["scale"], bestseller_search=found["search"])
        elif found:  # a plain solid has no look, motif or scale: only its color comes from bestsellers
            c.update(palette=found["palette"], bestseller_search=found["search"])
    return cells


def fill(cell: dict, version: str = TEMPLATE_VERSION) -> str:
    lines = []
    for line in (PROMPTS / f"{version}.txt").read_text().splitlines():
        if any(f"{{{slot}}}" in line and not cell.get(slot) for slot in ("style_look", "occasion", "scale", "motifs")):
            continue
        lines.append(line)
    values = {**cell, "kind": cell["kind_text"]}
    return "\n".join(lines).format(**values) + "\n"


if __name__ == "__main__":
    cells = with_bestsellers(grid())
    args = [a for a in sys.argv[1:] if not a.startswith("image_v")]
    version = next((a for a in sys.argv[1:] if a.startswith("image_v")), TEMPLATE_VERSION)
    chosen = [cells[int(args[0]) - 1]] if args else cells
    for c in chosen:
        print(f"=== {c['number']}: {c['pattern_type']} / {c['style']} / {c['audience']} / {c['kind']} / {c['typicality']} ({version}) ===")
        print(fill(c, version))
