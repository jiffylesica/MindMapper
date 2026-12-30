"""Tests for the settings: the real file is valid, and a bad one is refused."""
import pytest
from pydantic import ValidationError

from MindMap.config import CONFIG_FILE, load_settings


def test_the_real_settings_are_valid():
    settings = load_settings()
    assert settings.tasks.extract in settings.models
    assert "en.wikipedia.org" in settings.sites


def test_the_real_user_agent_names_us_without_an_email_address():
    user_agent = load_settings().politeness.user_agent
    assert user_agent.startswith("MindMapper/")
    assert "https://" in user_agent
    assert "@" not in user_agent


@pytest.mark.parametrize(
    ("line", "bad_line"),
    [
        ("max_usd = 1.0", "max_usd = -1.0"),
        ("max_usd = 1.0", "max_dollars = 1.0"),
        ("max_usd = 1.0", ""),
        ("seconds_before_search = 5.0", "seconds_before_search = 1.0"),
        ("input_usd_per_mtok = 4.0", "input_usd_per_mtok = 0.0"),
        ("inner_from = 0.3", "inner_from = 0.7"),
        ('extract = "claude-sonnet-5-6"', 'extract = "claude-sonet"'),
    ],
    ids=[
        "negative",
        "misspelled",
        "missing",
        "impolite",
        "free model",
        "rings in the wrong order",
        "unknown model",
    ],
)
def test_bad_settings_are_refused(tmp_path, line, bad_line):
    text = CONFIG_FILE.read_text(encoding="utf-8")
    assert line in text
    bad_file = tmp_path / "bad.toml"
    bad_file.write_text(text.replace(line, bad_line), encoding="utf-8")
    with pytest.raises(ValidationError):
        load_settings(bad_file)
