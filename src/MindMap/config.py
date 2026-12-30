"""Reads config/MindMap.toml and checks it. The settings themselves are in that file.

Tests: tests/test_config.py. Walkthrough: docs/walkthroughs/05-first-page/1-the-settings.md.
"""
import datetime
import tomllib
from pathlib import Path

from pydantic import Field

from MindMap.schema import MAX_TRUST_TIER, MIN_TRUST_TIER, SourceType, StrictModel

CONFIG_FILE = Path(__file__).parents[2] / "config" / "MindMap.toml"


class ModelSettings(StrictModel):
    name: str = Field(min_length=1)
    input_usd_per_mtok: float = Field(gt=0)
    output_usd_per_mtok: float = Field(gt=0)
    prices_checked: datetime.date
    max_tokens: int = Field(gt=0)


class BudgetSettings(StrictModel):
    max_steps: int = Field(ge=0)
    max_pages: int = Field(ge=0)
    max_usd: float = Field(ge=0)
    max_seconds: float = Field(ge=0)


class PolitenessSettings(StrictModel):
    user_agent: str = Field(min_length=1)
    # Wikipedia's rules: https://wikitech.wikimedia.org/wiki/Robot_policy (lecture 03, section 6).
    seconds_between_requests: float = Field(ge=2)
    seconds_before_search: float = Field(ge=5)


class SiteSettings(StrictModel):
    trust_tier: int = Field(ge=MIN_TRUST_TIER, le=MAX_TRUST_TIER)
    source_type: SourceType


class Settings(StrictModel):
    model: ModelSettings
    budget: BudgetSettings
    politeness: PolitenessSettings
    trust_tiers: dict[str, str]  # what each number means, for people to read
    sites: dict[str, SiteSettings]


def load_settings(config_file: Path = CONFIG_FILE) -> Settings:
    """Read the settings. A missing, unknown or impossible value raises a ValidationError."""
    return Settings.model_validate(tomllib.loads(config_file.read_text(encoding="utf-8")))
