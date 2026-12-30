"""Reads config/MindMap.toml and checks it. The settings themselves are in that file.

Tests: tests/test_config.py. Walkthrough: docs/walkthroughs/18-first-page/1-the-settings.md.
"""
import datetime
import tomllib
from pathlib import Path

from pydantic import Field, model_validator

from MindMap.schema import MAX_TRUST_TIER, MIN_TRUST_TIER, SourceType, StrictModel

CONFIG_FILE = Path(__file__).parents[2] / "config" / "MindMap.toml"


class ModelSettings(StrictModel):
    input_usd_per_mtok: float = Field(gt=0)
    output_usd_per_mtok: float = Field(gt=0)
    prices_checked: datetime.date
    max_tokens: int = Field(gt=0)
    max_input_tokens: int | None = Field(default=None, gt=0)  # the prices hold up to here


class TaskSettings(StrictModel):
    extract: str


class BudgetSettings(StrictModel):
    max_steps: int = Field(ge=0)
    max_pages: int = Field(ge=0)
    max_usd: float = Field(ge=0)
    max_seconds: float = Field(ge=0)


class MapSettings(StrictModel):
    pages_weight: float = Field(ge=0, le=1)
    core_from: float = Field(ge=0, le=1)
    inner_from: float = Field(ge=0, le=1)
    shown_from: float = Field(ge=0, le=1)
    max_core: int = Field(ge=1)
    max_inner: int = Field(ge=0)
    max_outer: int = Field(ge=0)
    max_people: int = Field(ge=0)

    @model_validator(mode="after")
    def check_order_of_limits(self) -> "MapSettings":
        if not self.core_from > self.inner_from > self.shown_from:
            raise ValueError("core_from must be above inner_from, and inner_from above shown_from")
        return self


class PolitenessSettings(StrictModel):
    user_agent: str = Field(min_length=1)
    # Wikipedia's rules: https://wikitech.wikimedia.org/wiki/Robot_policy (lecture 03, section 6).
    seconds_between_requests: float = Field(ge=2)
    seconds_before_search: float = Field(ge=5)


class SiteSettings(StrictModel):
    trust_tier: int = Field(ge=MIN_TRUST_TIER, le=MAX_TRUST_TIER)
    source_type: SourceType


class Settings(StrictModel):
    tasks: TaskSettings
    models: dict[str, ModelSettings]
    budget: BudgetSettings
    map: MapSettings
    politeness: PolitenessSettings
    trust_tiers: dict[str, str]  # what each number means, for people to read
    sites: dict[str, SiteSettings]

    @model_validator(mode="after")
    def check_tasks_name_known_models(self) -> "Settings":
        if self.tasks.extract not in self.models:
            raise ValueError(f"tasks.extract names an unknown model: {self.tasks.extract}")
        return self


def load_settings(config_file: Path = CONFIG_FILE) -> Settings:
    """Read the settings. A missing, unknown or impossible value raises a ValidationError."""
    return Settings.model_validate(tomllib.loads(config_file.read_text(encoding="utf-8")))
