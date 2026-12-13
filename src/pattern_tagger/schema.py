"""The listing a model produces for one design image.

Output fields are the audience, the title, the tags (1 to 5 per category, most
relevant first) and the description. They are compared against the benchmark. Supporting fields exist so the judge can grade
and so failures can be explained; they have no real-data counterpart.
"""

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

MAX_PER_CATEGORY = 5
# A plain solid (pattern tag "solid") has nothing drawn, made or evoked: subject, theme and
# technique may stay empty, and color takes their room, since the color is the design.
SOLID_EMPTY_OK = ("subject", "theme", "technique")
MAX_SOLID_COLORS = 10
TITLE_MIN_CHARS = 3
TITLE_MAX_CHARS = 66
DESCRIPTION_MAX_CHARS = 150  # Spoonflower's limit


# Spoonflower's six broad styles (top menu: Wallpaper > Styles, Decor > Styles).
# Every design fits at least one.
SpoonflowerStyle = Literal["minimal", "classic", "whimsical", "maximal", "modern", "earthy"]

# Who the design is mainly for, following Spoonflower's product sections (Wallpaper and
# Murals vs Fabric). Every design gets at least one. Event buyers are covered by
# occasion words in the `use` tags (wedding, party), not by an audience.
Audience = Literal["interiors", "makers"]
AUDIENCES = {
    "interiors": "wallpaper and murals: interior designers, residential and commercial spaces",
    "makers": "fabric: quilters, sewists, crafters and small maker businesses",
}

# Spoonflower's broad colors (top menu: Fabric > Colors, Wallpaper > Colors; shop color filter).
# Every design's color tags include at least one.
SPOONFLOWER_COLORS = ("blue", "green", "pink", "black", "yellow", "white", "brown", "purple", "red", "grey", "orange")


def _ranked(definition: str, min_length: int = 1) -> object:
    return Field(
        min_length=min_length,
        description=(
            f"{definition} 1 to {MAX_PER_CATEGORY} tags. With 2 or more, mix specific and general words: "
            "the most specific true word first (unless it is already in the title), and at least one general word too (chintz, then floral). "
            "At least one; add more only if they fit. Write a multi-word tag with spaces, as buyers type it (art nouveau), "
            "never with hyphens; keep a hyphen only in a word that normally has one (hand-drawn)."
        ),
    )


class Tags(BaseModel):
    """The tags that apply most strongly to the design: 1 to 5 per category, most
    relevant first. Every category needs at least one, except in a plain solid (below). With 2 or more tags, a category holds
    both specific and general words, specific first (grandmillennial, then traditional)."""

    subject: list[str] = _ranked(
        "What is actually drawn in the design (fox, lemon, mushroom), or what it is doing (sleeping). In an abstract "
        "design, the shapes or marks, named as buyers search them (arches, waves, squiggles, brushstrokes, confetti), in "
        "other words than the pattern tags. Only things "
        "visible in the image: no themes, settings or guesses (woodland, forest, autumn). Empty only in a plain "
        "solid (pattern: solid).",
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
        "lines -> coastal, navy stripes -> nautical). Empty only in a plain solid (pattern: solid).",
        min_length=0,
    )
    style: list[str] = _ranked("The interior, decor or trend look the design suits (grandmillennial, japandi, art deco, cottagecore, boho). Not a theme or a subject.")
    pattern: list[str] = _ranked(
        "The pattern type and layout (floral, stripes, damask, gingham, ditsy, toile de jouy, leopard print; solid for a "
        "plain color with nothing drawn). "
        "Add a scale tag only when the scale is unusually small (micro mini, small scale) or unusually "
        "large (large scale, oversized); never tag a normal, medium scale."
    )
    mood: list[str] = _ranked("The feeling the design gives (romantic, nostalgic, moody, playful; general: cute, pretty, fun).")
    color: list[str] = _ranked(
        "The colors as an interior designer would name them: specific color names, most dominant first "
        "(sage, terracotta, dusty rose, navy, ochre), then tone and undertone (warm, cool, muted, jewel tone, "
        f"dusty). Also include at least one of Spoonflower's broad colors: {', '.join(SPOONFLOWER_COLORS)}. "
        f"In a plain solid, color carries the listing: up to {MAX_SOLID_COLORS} tags, every shade name buyers "
        "would search for it (sage, eucalyptus, celadon), then tone, undertone and the broad color."
    )
    technique: list[str] = _ranked(
        "How the artwork looks made (watercolor, block print, linocut, gouache, flat, hand-drawn). The fabric is "
        "printed, so a material look gets 'faux' (faux linen, faux embroidery). Empty only in a plain solid "
        "(pattern: solid).",
        min_length=0,
    )
    use: list[str] = _ranked("Where or for whom buyers would use it: room, project, season, occasion or who it is for (nursery, kitchen, quilt, christmas, baby girl; blender for a basic print makers use to coordinate).")

    @field_validator("*")
    @classmethod
    def clean(cls, words: list[str], info) -> list[str]:
        # Multi-word tags keep single spaces, as buyers type them ("art nouveau").
        # Spoonflower spells it grey: "gray" -> "grey".
        words = [re.sub(r"\s+", " ", w.strip().lower()) for w in words]
        words = [re.sub(r"(?<![a-z])gray(?![a-z])", "grey", w) for w in words]
        limit = MAX_SOLID_COLORS if info.field_name == "color" else MAX_PER_CATEGORY  # color over 5: solids only, checked below
        if len(words) > limit:
            raise ValueError(f"{info.field_name}: at most {limit} tags, got {len(words)}")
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
            return self
        for name in SOLID_EMPTY_OK:
            if not getattr(self, name):
                raise ValueError(f"{name}: at least one tag (only a plain solid, pattern: solid, may leave it empty)")
        if len(self.color) > MAX_PER_CATEGORY:
            raise ValueError(f"color: at most {MAX_PER_CATEGORY} tags (up to {MAX_SOLID_COLORS} only in a plain solid)")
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

    def all_words(self) -> set[str]:
        return {w for name in type(self).model_fields for w in getattr(self, name)}


class TagReason(BaseModel):
    tag: str
    why: str = Field(description="One line: why this tag fits this design")


class Listing(BaseModel):
    # Fields are in the order the model writes them: it looks first, decides who the
    # design is for, then titles, tags, and describes.
    # Supporting field (judge-only)
    design_summary: str = Field(description="What is visibly in the design: every drawn thing and what it is doing (a fox sleeping, leaves scattered), pattern type, colors, layout, scale. Facts only.")
    audience: list[Audience] = Field(
        min_length=1,
        max_length=len(AUDIENCES),
        description=(
            "Who would mainly buy this design, best fit first. At least one; add others only if they clearly fit. "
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
            "in, with, and, the (Cozy Cottagecore Woodland Fox Toss Watercolor Nursery). Add a color only when it defines "
            "the design (a black and white toile, an all-blush floral), in the word a buyer would describe it with (Blush, "
            "Navy), not necessarily one of Spoonflower's broad colors, and put it last (first in a plain solid, where the color is the design). Drop the least "
            f"relevant categories when they don't fit. {TITLE_MIN_CHARS} to {TITLE_MAX_CHARS} characters. "
            "No punctuation; multi-word terms keep their spaces (Mid Century Modern, Lily of the Valley), and only a word that "
            "normally has a hyphen keeps it (Hand-Drawn). "
            "Title words are not used again in the tags."
        ),
    )
    tags: Tags
    description: str = Field(
        max_length=DESCRIPTION_MAX_CHARS,
        description=(
            f"Spoonflower design description for buyers: 1 or 2 natural sentences, at most {DESCRIPTION_MAX_CHARS} "
            "characters, that help buyers picture using the design. Use words the title and tags don't already "
            "use (tags say dusty rose, so the description says blush); search already matches plurals and "
            "spelling variants, so those add nothing. No keyword lists."
        ),
    )

    @field_validator("title")
    @classmethod
    def no_punctuation(cls, title: str) -> str:
        found = sorted(set(re.findall(r"[^\w -]|_", title)))
        if found:
            raise ValueError(f"title has punctuation {found}: only a hyphen inside a normally hyphenated word is allowed")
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
