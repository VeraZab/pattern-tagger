"""The listing a model produces for one design image.

Output fields are the title, the tags (1 to 5 per category, most relevant
first) and the description. They are compared against the benchmark. Supporting fields exist so the judge can grade
and so failures can be explained; they have no real-data counterpart.
"""

import re
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

MAX_PER_CATEGORY = 5
TITLE_MIN_CHARS = 3
TITLE_MAX_CHARS = 66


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


class TagKind(str, Enum):
    # SEO side
    SUBJECT = "subject"  # what is drawn, named freely from the image (fox, lemon)
    THEME = "theme"  # the world the subjects belong to (woodland, nautical)
    PATTERN = "pattern"  # pattern type and layout (floral, damask, stripes, gingham, leopard-print)
    COLOR = "color"  # designer color names, tone and undertone, plus a Spoonflower broad color (sage, warm, green)
    TECHNIQUE = "technique"  # how the artwork looks made (watercolor, linocut, flat, faux-linen)
    # Interior side
    SPOONFLOWER_STYLE = "spoonflower_style"  # Spoonflower's six broad styles (minimal, classic, whimsical, maximal, modern, earthy)
    STYLE = "style"  # an interior, decor or trend look (boho, art-deco, cottagecore, japandi)
    USE = "use"  # room, project, season, occasion or who it is for (nursery, quilt, christmas, baby-girl)
    MOOD = "mood"  # the feeling it gives, specific first, then general (romantic, cozy, cute)


def _ranked(definition: str) -> object:
    return Field(
        min_length=1,
        description=(
            f"{definition} 1 to {MAX_PER_CATEGORY} tags. With 2 or more, mix specific and general words: "
            "the most specific true word first, and at least one general word too (chintz, then floral). "
            "At least one; add more only if they fit. Join the words of a multi-word tag with hyphens (art-nouveau)."
        ),
    )


class Tags(BaseModel):
    """The tags that apply most strongly to the design: 1 to 5 per category, most
    relevant first. Every category needs at least one. With 2 or more tags, a category holds
    both specific and general words, specific first (grandmillennial, then traditional)."""

    subject: list[str] = _ranked(
        "What is actually drawn in the design, most prominent first (fox, lemon, mushroom). Only things "
        "visible in the image: no themes, settings or guesses (woodland, forest, autumn)."
    )
    # Not _ranked: the model picks from six fixed words, so the shared free-text wording doesn't apply
    spoonflower_style: list[SpoonflowerStyle] = Field(
        min_length=1,
        description="Which of Spoonflower's six broad styles the design fits, best fit first. At least one.",
    )
    theme: list[str] = _ranked("The world the subjects belong to (fox + mushroom + fern -> woodland; anchor + shell -> nautical; planets -> space).")
    style: list[str] = _ranked("The interior, decor or trend look the design suits (grandmillennial, japandi, art-deco, cottagecore, boho). Not a theme or a subject.")
    pattern: list[str] = _ranked(
        "The pattern type and layout (floral, stripes, damask, gingham, ditsy, toile-de-jouy, leopard-print). "
        "Add a scale tag only when the scale is unusually small (micro-mini, small-scale) or unusually "
        "large (large-scale, oversized); never tag a normal, medium scale."
    )
    mood: list[str] = _ranked("The feeling the design gives (romantic, nostalgic, moody, playful; general: cute, pretty, fun).")
    color: list[str] = _ranked(
        "The colors as an interior designer would name them: specific color names, most dominant first "
        "(sage, terracotta, dusty-rose, navy, ochre), then tone and undertone (warm, cool, muted, jewel-tone, "
        f"dusty). Also include at least one of Spoonflower's broad colors: {', '.join(SPOONFLOWER_COLORS)}."
    )
    technique: list[str] = _ranked("How the artwork looks made (watercolor, block-print, linocut, gouache, flat, hand-drawn). The fabric is printed, so a material look gets 'faux' (faux-linen, faux-embroidery).")
    use: list[str] = _ranked("Where or for whom buyers would use it: room, project, season, occasion or who it is for (nursery, kitchen, quilt, christmas, baby-girl).")

    @field_validator("*")
    @classmethod
    def clean(cls, words: list[str], info) -> list[str]:
        # Multi-word tags stay together as one tag: "art nouveau" -> "art-nouveau".
        # Spoonflower spells it grey: "gray" -> "grey".
        words = [re.sub(r"[\s-]+", "-", w.strip().lower()) for w in words]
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
    kind: TagKind
    why: str = Field(description="One line: why this tag fits this design")


class Listing(BaseModel):
    # Fields are in the order the model writes them: it looks first, decides who the
    # design is for, then titles, tags, and describes.
    # Supporting field (judge-only)
    design_summary: str = Field(description="What is visibly in the design: motif, pattern type, colors, layout, scale. Facts only.")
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
            "Spoonflower design title: ideally the single most prominent word from each tag category "
            "(subject, theme, style, pattern, mood, color, technique, use), most relevant first and colors "
            "always last, with no filler words like in, with, and, the (Cozy Cottagecore Woodland Fox Toss Watercolor Nursery Sage). Drop the least "
            f"relevant categories when they don't fit. {TITLE_MIN_CHARS} to {TITLE_MAX_CHARS} characters. "
            "No punctuation, except hyphens that keep a multi-word term together (Mid-Century-Modern, Lily-of-the-Valley)."
        ),
    )
    tags: Tags
    description: str = Field(
        description=(
            "Spoonflower design description for buyers, 2 to 4 sentences. Cover still more search terms: use "
            "synonyms and related words instead of repeating the title or the tags (tags say dusty-rose, so "
            "the description says blush pink). Natural sentences, no keyword lists."
        )
    )

    @field_validator("title")
    @classmethod
    def no_punctuation(cls, title: str) -> str:
        found = sorted(set(re.findall(r"[^\w -]|_", title)))
        if found:
            raise ValueError(f"title has punctuation {found}: only hyphens are allowed, to join a multi-word term")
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
