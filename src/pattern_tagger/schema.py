"""The listing a model produces for one design image.

Output fields mirror what a real Spoonflower listing has (title, tags) and are
compared against the benchmark. Supporting fields exist so the judge can grade
and so failures can be explained; they have no real-data counterpart.
"""

from enum import Enum

from pydantic import BaseModel, Field, field_validator

TAG_COUNT = 13
MAX_TAG_CHARS = 20


class TagKind(str, Enum):
    # SEO side
    SUBJECT = "subject"  # the motif, named freely from the image (fox, lemon)
    PATTERN = "pattern"  # pattern type and layout (floral, damask, stripes, gingham, leopard print)
    COLOR = "color"
    TECHNIQUE = "technique"
    # Interior side
    STYLE = "style"
    USE = "use"
    MOOD = "mood"


class TagReason(BaseModel):
    tag: str
    kind: TagKind
    why: str = Field(description="One line: why this tag fits this design")


class Listing(BaseModel):
    # Output fields (benchmarked)
    title: str = Field(description="Spoonflower design title, leading with the main search term")
    tags: list[str] = Field(description=f"Exactly {TAG_COUNT} tags, each at most {MAX_TAG_CHARS} characters")

    # Supporting fields (judge-only)
    design_summary: str = Field(description="What is visibly in the design: motif, pattern type, colors, layout, scale. Facts only.")
    tag_rationale: list[TagReason] = Field(description="One entry per tag, same order as tags")
    ip_risk: str = Field(description="Risky terms (trademarks, characters, brand styles, claims), or 'none' plus a reason. Never blank.")

    @field_validator("tags")
    @classmethod
    def check_tags(cls, tags: list[str]) -> list[str]:
        tags = [t.strip().lower() for t in tags]
        if len(tags) != TAG_COUNT:
            raise ValueError(f"need exactly {TAG_COUNT} tags, got {len(tags)}")
        too_long = [t for t in tags if len(t) > MAX_TAG_CHARS]
        if too_long:
            raise ValueError(f"tags over {MAX_TAG_CHARS} chars: {too_long}")
        if len(set(tags)) != len(tags):
            raise ValueError("duplicate tags")
        return tags

    @field_validator("ip_risk")
    @classmethod
    def check_ip_risk(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("ip_risk must not be blank; write 'none' plus a reason")
        return v

    # TODO: add a title length limit once Spoonflower's real limit is confirmed.
