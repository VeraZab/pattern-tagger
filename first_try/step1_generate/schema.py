"""The listing a model produces for one design image.

Output fields are the audience, the title, the tags (1 to 10 per category, about 5
usually, most relevant first) and the description. They are compared against the benchmark. Supporting fields exist so the judge can grade
and so failures can be explained; they have no real-data counterpart.
"""

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

MAX_PER_CATEGORY = 10  # a hard cap; most categories should have about TARGET_PER_CATEGORY
TARGET_PER_CATEGORY = 5
# A plain solid (pattern tag "solid") has nothing drawn, made or evoked: subject, theme and
# technique may stay empty, and color takes their room, since the color is the design.
# A textured solid (pattern tag "textured solid": one color with only a texture, like faux
# linen) is treated the same, except that technique is required and also gets extra room,
# and theme is still used when the texture evokes one (grasscloth -> coastal).
SOLID_EMPTY_OK = ("subject", "theme", "technique")
TEXTURED_SOLID_EMPTY_OK = ("subject", "theme")
TITLE_MIN_CHARS = 3
TITLE_MAX_CHARS = 66
DESCRIPTION_MAX_CHARS = 150  # Spoonflower's limit


# Spoonflower's six broad styles (top menu: Wallpaper > Styles, Decor > Styles).
# Every design fits at least one.
SpoonflowerStyle = Literal["minimal", "classic", "whimsical", "maximal", "modern", "earthy"]

# Who the design is mainly for, following Spoonflower's product sections (Wallpaper and
# Murals vs Fabric). Every design gets exactly one, the best fit. Event buyers are covered by
# occasion words in the `use` tags (wedding, party), not by an audience.
Audience = Literal["interiors", "makers"]
AUDIENCES = {
    "interiors": "wallpaper and murals: interior designers, residential and commercial spaces",
    "makers": "fabric: quilters, sewists, crafters and small maker businesses",
}

# Spoonflower's broad colors (top menu: Fabric > Colors, Wallpaper > Colors; shop color filter).
# Every design's color tags include at least one.
SPOONFLOWER_COLORS = ("blue", "green", "pink", "black", "yellow", "white", "brown", "purple", "red", "grey", "orange")


# Words buyers never search, on any design (rubric D1, always-bad words). Whole tags only.
NEVER_TAGS = frozenset(
    "digital, digital art, digital drawing, digital illustration, digital vector, digital graphic, illustration, illustrated, "
    "flat graphic, flat graphics, flat fill, hard edge, crisp edges, linework, monoline, opaque, matte, soft shading, "
    "allover, repeating, continuous, shapes, quadrants, motif, parallel lines, crisscross, pen sketch, frock, period drama, "
    "home decor, crafts, crafting, flat color, digital render, drawing, "
    "directional, half drop, xmas, footwear, smart, puppytooth, stems, "
    "fabric, wallpaper, print, pattern, design, textile".split(", ")  # on their own; leopard print is fine
)


def _ranked(definition: str, min_length: int = 1, only_visible: bool = False) -> object:
    """only_visible: pattern and technique. Aiming for 5 brought in untrue words (v5), no target made them too short (v6)."""
    if only_visible:
        count = "3 to 5 tags, each one clearly visible in the image (a plain or textured solid has its own count)."
        fill = "Look for the kind, type, layout or marks before reaching for a rare word."
    else:
        count = f"1 to {MAX_PER_CATEGORY} tags, usually about {TARGET_PER_CATEGORY}."
        fill = (
            f"Use about {TARGET_PER_CATEGORY} whenever that many true, useful words a buyer would search exist, fewer only when they don't; "
            f"go past {TARGET_PER_CATEGORY} (up to {MAX_PER_CATEGORY}) only with words just as relevant; never pad with weak words (crafts, nice)."
        )
    return Field(
        min_length=min_length,
        description=(
            f"{definition} {count} With 2 or more, most are specific and at least one is a "
            "general word (chintz, then floral); a plain word that clearly fits is never left out for a specific one. "
            f"{fill} Write a multi-word tag with spaces, as buyers type it (art nouveau), "
            "never with hyphens; keep a hyphen only in a word that normally has one (hand-drawn)."
        ),
    )


class Tags(BaseModel):
    """The tags that apply most strongly to the design: 1 to 10 per category (about 5 usually), most
    relevant first. Every category needs at least one, except in a plain or textured solid (below). With 2 or more tags, a category is
    mostly specific words with at least one general word (grandmillennial, then traditional)."""

    subject: list[str] = _ranked(
        "What is actually drawn in the design (fox, lemon, mushroom), or what it is doing (sleeping). In an abstract "
        "design, the shapes or marks, named as buyers search them (arches, waves, squiggles, brushstrokes, confetti). Only things "
        "visible in the image: no themes, settings or guesses (woodland, forest, autumn). Empty only in a plain "
        "or textured solid (pattern: solid or textured solid).",
        min_length=0,
    )
    # Not _ranked: the model picks from six fixed words, so the shared free-text wording doesn't apply
    spoonflower_style: list[SpoonflowerStyle] = Field(
        min_length=1,
        description="Which of Spoonflower's six broad styles the design fits, best fit first. At least one.",
    )
    theme: list[str] = _ranked(
        "The world the design belongs to or evokes (fox + mushroom + fern -> woodland; anchor + shell -> nautical; "
        "planets -> space). For an abstract design, what it reminds you of (terracotta arches -> desert, blue wavy "
        "lines -> coastal, navy stripes -> nautical). Empty only in a plain solid (pattern: solid), "
        "or in a textured solid whose texture evokes no theme (grasscloth -> coastal does).",
        min_length=0,
    )
    style: list[str] = _ranked(
        "The interior, decor or trend look the design suits (grandmillennial, japandi, art deco, cottagecore, boho). Not a theme or a subject. "
        "Only a look the design clearly shows; when unsure, a general look word (retro, traditional) instead of a niche one (japandi, americana)."
    )
    pattern: list[str] = _ranked(
        "The pattern type and layout (floral, stripes, damask, gingham, ditsy, toile de jouy, leopard print), a specific type only when the design really is one (solid for a "
        "plain color with nothing drawn; textured solid for one color with only a texture, like faux linen). "
        "Add a scale tag only when the scale is unusually small (micro mini, small scale) or unusually "
        "large (large scale, oversized); never tag a normal, medium scale.",
        only_visible=True,
    )
    mood: list[str] = _ranked("The feeling the subject and the whole color story give together (romantic, nostalgic, moody, playful), each tag a different feeling: never two a buyer would be just as happy with (calm and serene).")
    color: list[str] = _ranked(
        "The colors as an interior designer would name them: specific color names, most dominant first "
        "(sage, terracotta, dusty rose, navy, ochre; neon for colors that glow, even light ones, pastel only for soft, chalky ones), then tone and undertone (warm, cool, muted, jewel tone, "
        f"dusty). Also include at least one of Spoonflower's broad colors: {', '.join(SPOONFLOWER_COLORS)}. "
        f"In a plain or textured solid, color carries the listing: up to {MAX_PER_CATEGORY} tags, more shade names buyers "
        "would search for it than the title holds (pistachio, laurel, seafoam), then tone, undertone and the broad color."
    )
    technique: list[str] = _ranked(
        "How the artwork looks made (watercolor, block print, linocut, gouache, hand-drawn), never how the file was made (digital), except vector on crisp, evenly colored shapes. The fabric is "
        "printed, so a material look gets 'faux' (faux linen, faux embroidery); a texture design (linen, grasscloth, "
        "plaster, concrete) gets a faux technique tag (faux linen, faux texture). Empty only in a plain solid "
        f"(pattern: solid). In a textured solid, up to {MAX_PER_CATEGORY} tags that describe the texture "
        "(faux linen, slubby, coarse, nubby, heathered).",
        min_length=0,
        only_visible=True,
    )
    use: list[str] = _ranked("Read the title and the other tags together and name what a design like that would be for (neon summer roses -> swimwear): room, project, season, occasion or who it is for (nursery, kitchen, quilt, christmas, baby girl; blender for a basic print makers use to coordinate).")

    @field_validator("*")
    @classmethod
    def clean(cls, words: list[str], info) -> list[str]:
        # Multi-word tags keep single spaces, as buyers type them ("art nouveau").
        # Spoonflower spells it grey: "gray" -> "grey".
        words = [re.sub(r"\s+", " ", w.strip().lower()) for w in words]
        words = [re.sub(r"(?<![a-z])gray(?![a-z])", "grey", w) for w in words]
        if len(words) > MAX_PER_CATEGORY:
            raise ValueError(f"{info.field_name}: at most {MAX_PER_CATEGORY} tags, got {len(words)}")
        if len(set(words)) != len(words):
            raise ValueError(f"{info.field_name}: duplicate tags")
        return words

    @field_validator("color")
    @classmethod
    def has_spoonflower_color(cls, colors: list[str]) -> list[str]:
        if not any(c in SPOONFLOWER_COLORS for c in colors):
            raise ValueError(f"color: include at least one of Spoonflower's broad colors: {', '.join(SPOONFLOWER_COLORS)}")
        return colors

    @model_validator(mode="after")
    def solid_rules(self) -> "Tags":
        if "solid" in self.pattern:
            empty_ok = SOLID_EMPTY_OK
        elif "textured solid" in self.pattern:
            empty_ok = TEXTURED_SOLID_EMPTY_OK
        else:
            empty_ok = ()
        for name in set(SOLID_EMPTY_OK) - set(empty_ok):
            if not getattr(self, name):
                who = "a plain solid" if name == "technique" else "a plain or textured solid"
                raise ValueError(f"{name}: at least one tag (only {who} may leave it empty)")
        return self

    @model_validator(mode="after")
    def no_word_twice(self) -> "Tags":
        seen: dict[str, str] = {}
        for name in type(self).model_fields:
            for w in getattr(self, name):
                if w in seen:
                    raise ValueError(f"'{w}' is in both {seen[w]} and {name}")
                seen[w] = name
        return self

    @model_validator(mode="after")
    def never_searched(self) -> "Tags":
        found = sorted(self.all_words() & NEVER_TAGS)
        if found:
            raise ValueError(f"buyers never search {found}: remove them or use a true, searched word instead")
        return self

    @model_validator(mode="after")
    def no_tag_inside_another(self) -> "Tags":
        # geometric + geometric shapes; garden + cottage garden. Colors may overlap (jade green,
        # green), and a textured solid may also repeat solid (rubric D3).
        tags = [w for name in type(self).model_fields if name not in ("color", "spoonflower_style") for w in getattr(self, name)]
        bad = [(a, b) for a in tags for b in tags if a != b and a != "solid" and set(a.split()) <= set(b.split())]
        if bad:
            raise ValueError("a tag is another tag with a word added: " + "; ".join(f"'{a}' is inside '{b}'" for a, b in bad) + ". Reword or drop one of each")
        return self

    def all_words(self) -> set[str]:
        return {w for name in type(self).model_fields for w in getattr(self, name)}


class TagReason(BaseModel):
    tag: str
    why: str = Field(description="One line: why this tag fits this design")


class Listing(BaseModel):
    # Fields are in the order the model writes them: it looks first, decides who the
    # design is for, then titles, tags, and describes.
    # Supporting field (judge-only)
    design_summary: str = Field(description="What is visibly in the design, the most obvious things first: every drawn thing and what it is doing (a fox sleeping, leaves scattered), any lettering and its alphabet, pattern type, colors, layout (also as it reads from a distance), scale. Facts only. Its most prominent things all go in the title or a tag.")
    audience: Audience = Field(
        description=(
            "The one audience who would mainly buy this design, judged from the color story as much as the subject. "
            + "; ".join(f"{k} = {v}" for k, v in AUDIENCES.items())
            + ". Choose this before titling and tagging, and let it steer the use and style tags."
        ),
    )
    # audience is an output field too: it steers the tags and is a segment in the analysis

    # Output fields (benchmarked)
    title: str = Field(
        min_length=TITLE_MIN_CHARS,
        max_length=TITLE_MAX_CHARS,
        description=(
            "Spoonflower design title: ideally the single most specific true word from each tag category "
            "(subject, theme, style, pattern, mood, technique, use), most relevant first, with no filler words like "
            "in, with, and, the, except inside a term that needs one, Arts and Crafts (Cozy Cottagecore Woodland Fox Toss Watercolor Nursery). A broad word (Floral, Geometric) only when no more "
            "specific word buyers search is equally true. Name the main subject, or two when two are clearly the main ones, or the theme instead "
            "when there are more or none stands out (Safari, not Lion Giraffe Elephant). Add a color only when it defines "
            "the design (a black and white toile, an all-blush floral), in the word a buyer would describe it with (Blush, "
            "Navy), not necessarily one of Spoonflower's broad colors, and put it last. A use word (Nursery, Quilt) only "
            "when the fit is really clear (Nursery on a baby animal print), never as a guess; Accent Wall only on a statement design. A plain solid's title says what it is: "
            "Plain Solid, then several shade names buyers would search for its color (Plain Solid Sage Green Eucalyptus "
            "Celadon), with no use or style words. A textured solid names the texture, then several shade names (Faux "
            "Linen Texture Olive Moss Khaki), with no use or style words. Drop the least "
            f"relevant categories when they don't fit. {TITLE_MIN_CHARS} to {TITLE_MAX_CHARS} characters. "
            "No punctuation; multi-word terms keep their spaces (Mid Century Modern, Lily of the Valley), and only a word that "
            "normally has a hyphen or an apostrophe keeps it (Hand-Drawn, St Patrick's Day). "
            "Title words are not used again in the tags, except that a broad color tag may repeat a color word, and a "
            "plain or textured solid may repeat solid and its texture."
        ),
    )
    tags: Tags
    description: str = Field(
        max_length=DESCRIPTION_MAX_CHARS,
        description=(
            f"Spoonflower design description for buyers: 1 or 2 natural sentences, at most {DESCRIPTION_MAX_CHARS} "
            "characters, that help buyers picture using the design, in everyday words. Use words the title and tags don't already "
            "use (tags say dusty rose, so the description says blush); search already matches plurals and "
            "spelling variants, so those add nothing. No keyword lists."
        ),
    )

    @field_validator("title")
    @classmethod
    def no_punctuation(cls, title: str) -> str:
        title = title.replace("\u2019", "'")
        found = sorted(set(re.findall(r"[^\w -]|_", re.sub(r"(?<=\w)'(?=\w)", "", title))))
        if found:
            raise ValueError(f"title has punctuation {found}: only a hyphen or an apostrophe inside a word that normally has one is allowed")
        return title

    # Supporting fields (judge-only)
    tag_rationale: list[TagReason] = Field(description="One entry per tag, in the order of the categories in tags")
    ip_risk: str = Field(description="Risky terms (trademarks, characters, brand styles, claims), or 'none' plus a reason. Never blank.")

    @field_validator("ip_risk")
    @classmethod
    def check_ip_risk(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("ip_risk must not be blank; write 'none' plus a reason")
        return v

    # Version A (baseline) gives the model no vocabulary. final_vocabulary.csv is used
    # afterwards to measure the tags (Spoonflower term share, skipped words).
