# Part 1: The settings

*Walkthrough 18 · [Overview](0-overview.md) · Next: [Part 2, The command](2-the-command.md)*

Until now, the settings file was only text. No code read it. This part shows what's in it now, and how a small file, `src/MindMap/config.py`, turns it into something that the program can use.

## What changed in the settings file

**Each job has a model, and each model has its own settings.** (This part changed later the same day, when we added [a choice of models](../19-model-choice/0-overview.md).)

```toml
# Which model does which job. Each name must be one of the models below.
[tasks]
extract = "claude-sonnet-5-6"

# Prices are in dollars per million tokens, from
# https://platform.claude.com/docs/en/about-claude/pricing . max_tokens is the longest answer
# that we pay for. The model's thinking counts too.
[models."claude-haiku-5-5"]
input_usd_per_mtok = 0.10
output_usd_per_mtok = 0.50
prices_checked = 2026-12-30
max_tokens = 16000
# Longer questions cost five times as much, so we don't send them.
max_input_tokens = 100000
```

`[tasks]` says which model does which job. The first real page was read by Opus, which you chose then. Now it's Sonnet, at half the price. (Sonnet and Opus stand below Haiku in the file, with the same lines except the last.)

The prices are from Anthropic's pricing page. An answer from the API tells us how many tokens were used, but not what they cost, so our own code has to know the prices. That's why they stand with the model that they belong to. `prices_checked` is there to remind you how old they are.

`max_input_tokens` is only there for Haiku. Above that length, it costs five times as much, and our sums would be wrong. So we don't send longer pages to it.

`max_tokens` is the longest answer we're willing to pay for. These Claude models always think before they answer, and that thinking counts too. So the limit has to be generous, or the answer gets cut off.

**The spending limit is 1 dollar.**

```toml
[budget]
# Hard limits per run. Set max_usd to 0.0 to turn all spending off.
max_steps = 30
max_pages = 40
max_usd = 1.0
max_seconds = 600
```

`max_usd` was 0 until now, which meant "never spend anything". The other three limits are for the agent in section 08. Nothing uses them yet.

**We say who we are.**

```toml
[politeness]
# Tells websites who we are and where to find us. No personal details.
user_agent = "MindMapper/0.0.1 (https://github.com/jiffylesica/MindMapper)"
seconds_between_requests = 2.0
seconds_before_search = 5.0
```

The `user_agent` is sent with every request. It names the program and links to your repository on GitHub, so Wikipedia's people can find out who's visiting. It has no email address in it, as you decided.

There used to be a line `respect_robots_txt = true`. I took it out. Our `fetch` always obeys `robots.txt`, whatever the file says. A switch that isn't connected to anything is misleading: you'd think that you could turn it off.

**The list of sites says how far we trust each one.**

```toml
# The ONLY sites the app may contact, and how far we trust each. Add entries deliberately.
[sites."en.wikipedia.org"]
trust_tier = 2
source_type = "reference"
```

Before, this was only a list of names. But `read` also needs a trust tier and a source type for each page. Now they stand together, so you can't allow a site and forget to say how far you trust it. The quotes around the name are needed because it has dots in it, and in TOML a dot has a meaning of its own.

## Reading and checking it

```python
"""Reads config/MindMap.toml and checks it. The settings themselves are in that file.

Tests: tests/test_config.py. Walkthrough: docs/walkthroughs/18-first-page/1-the-settings.md.
"""
import datetime
import tomllib
from pathlib import Path

from pydantic import Field, model_validator

from MindMap.schema import MAX_TRUST_TIER, MIN_TRUST_TIER, SourceType, StrictModel

CONFIG_FILE = Path(__file__).parents[2] / "config" / "MindMap.toml"
```

`tomllib` is Python's own reader for TOML files. `CONFIG_FILE` says where the file is, starting from this code file: `parents[0]` is the folder that this file is in (`MindMap`), `parents[1]` is `src`, and `parents[2]` is the project folder. So it works wherever you start the program from.

```python
class ModelSettings(StrictModel):
    input_usd_per_mtok: float = Field(gt=0)
    output_usd_per_mtok: float = Field(gt=0)
    prices_checked: datetime.date
    max_tokens: int = Field(gt=0)
    max_input_tokens: int | None = Field(default=None, gt=0)  # the prices hold up to here


class TaskSettings(StrictModel):
    extract: str
```

```python
class BudgetSettings(StrictModel):
    max_steps: int = Field(ge=0)
    max_pages: int = Field(ge=0)
    max_usd: float = Field(ge=0)
    max_seconds: float = Field(ge=0)
```

```python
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
```

(`MapSettings` was added for section 06. Its check makes sure that the limits of the rings are in order.)

```python
class PolitenessSettings(StrictModel):
    user_agent: str = Field(min_length=1)
    # Wikipedia's rules: https://wikitech.wikimedia.org/wiki/Robot_policy (lecture 03, section 6).
    seconds_between_requests: float = Field(ge=2)
    seconds_before_search: float = Field(ge=5)
```

```python
class SiteSettings(StrictModel):
    trust_tier: int = Field(ge=MIN_TRUST_TIER, le=MAX_TRUST_TIER)
    source_type: SourceType
```

```python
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
```

These are Pydantic models, like the ones in `schema.py`. One class for each heading in the file, and one that holds them all. `ge` means "at least", and `gt` means "more than".

Look at what some of the rules prevent:

- **`max_usd` can't be negative.** Zero is fine. It means "spend nothing".
- **Prices must be more than zero.** With a price of 0, every question would look free, and the spending limit would never stop anything.
- **A job can't name a model that isn't there.** A typing mistake in `[tasks]` is found before anything starts. This depends on two parts of the file at once, so a function at the end checks it, as in `Concept` in section 01.
- **The waiting times have a minimum.** They come from Wikipedia's rules. If someone is impatient and types `0.1`, the program refuses to start.
- **A misspelled setting is an error.** `StrictModel` refuses names that it doesn't know. If you type `max_dollars`, you hear about it at once. Otherwise, you'd believe that you had set a limit.

```python
def load_settings(config_file: Path = CONFIG_FILE) -> Settings:
    """Read the settings. A missing, unknown or impossible value raises a ValidationError."""
    return Settings.model_validate(tomllib.loads(config_file.read_text(encoding="utf-8")))
```

This reads the text, turns it into a dictionary, and checks it. If anything is wrong, you get a `ValidationError` that names the setting.

- **Why a class, and not just the dictionary?** With a dictionary, a mistake shows up in the middle of a run, when something asks for a setting that isn't there. This way, all settings are checked before anything is downloaded or paid for.

## Try it

```python
from MindMap.config import load_settings

settings = load_settings()
print(settings.budget.max_usd)
print(settings.sites["en.wikipedia.org"].trust_tier)
```
```text
1.0
2
```

**Next:** [Part 2, The command](2-the-command.md)
