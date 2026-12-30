"""Ontology schema (section 01): the typed shapes every stage passes around.

Spec: docs/lectures/01-ontology-schema/0-overview.md. Tests: tests/test_schema.py.
"""
import datetime
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

# Trust tiers run from 1 (most trusted) to 7 (least trusted); see config/MindMap.toml.
MIN_TRUST_TIER = 1
MAX_TRUST_TIER = 7

# Only real web addresses count as a source. Annotated attaches the rule to the type,
# so it can be reused on a single field or inside a list.
WebAddress = Annotated[str, Field(pattern=r"^https?://")]


class Ring(str, Enum):
    CORE = "core"
    INNER = "inner"
    OUTER = "outer"


class SourceType(str, Enum):
    REFERENCE = "reference"
    GLOSSARY = "glossary"
    ARTICLE = "article"
    PAPER = "paper"
    DATASET = "dataset"


class LinkType(str, Enum):
    IS_A_KIND_OF = "is_a_kind_of"
    IS_PART_OF = "is_part_of"
    IS_USED_FOR = "is_used_for"
    IS_RELATED_TO = "is_related_to"


class StrictModel(BaseModel):
    """Base for every model: unknown fields are an error, not silently dropped."""

    model_config = ConfigDict(extra="forbid")


class Source(StrictModel):
    title: str = Field(min_length=1)
    url: WebAddress
    # `datetime.date`, not `date`: a field called `date` would hide the type name.
    date: datetime.date | None = None
    trust_tier: int = Field(ge=MIN_TRUST_TIER, le=MAX_TRUST_TIER)
    source_type: SourceType


class Definition(StrictModel):
    text: str = Field(min_length=1)
    excerpt: str = Field(min_length=1)  # the page's own words that support the text
    source_url: WebAddress
    said_by: str | None = None
    said_on: datetime.date | None = None
    trust_tier: int = Field(ge=MIN_TRUST_TIER, le=MAX_TRUST_TIER)


class PlainEnglish(StrictModel):
    text: str = Field(min_length=1)
    readability_score: float | None = None  # computed later, so unknown at first


class Claim(StrictModel):
    """A statement plus where it came from. No claim without a source."""

    statement: str = Field(min_length=1)
    source_url: WebAddress
    excerpt: str = Field(min_length=1)


class Concept(StrictModel):
    name: str = Field(min_length=1)
    other_names: list[str] = Field(default_factory=list)
    ring: Ring | None = None  # extraction creates concepts before ranking assigns rings
    importance: float = Field(default=0.0, ge=0.0, le=1.0)
    definitions: list[Definition] = Field(default_factory=list)
    plain_english: PlainEnglish | None = None
    contested: bool = False

    @model_validator(mode="after")
    def check_definitions_match_flags(self) -> "Concept":
        if self.contested and len(self.definitions) < 2:
            raise ValueError("a contested concept needs at least 2 definitions")
        if self.plain_english is not None and len(self.definitions) < 1:
            raise ValueError("plain_english needs at least 1 sourced definition")
        return self


class Person(StrictModel):
    name: str = Field(min_length=1)
    why_they_matter: list[Claim] = Field(min_length=1)  # each reason carries its source


class Link(StrictModel):
    from_concept: str = Field(min_length=1)
    to_concept: str = Field(min_length=1)
    link_type: LinkType
    claim: Claim  # a relationship is a claim, so it must carry its source

    @model_validator(mode="after")
    def check_not_a_self_link(self) -> "Link":
        if self.from_concept == self.to_concept:
            raise ValueError("a link cannot point from a concept to itself")
        return self


class FieldSummary(StrictModel):
    text: str = Field(min_length=1)
    core_concepts: list[str] = Field(min_length=1)
