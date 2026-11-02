"""Tests for the configuration parser."""

from pathlib import Path

import pytest

from config import Config, ConfigError

VALID = """# comment
WIDTH=10
HEIGHT = 8
ENTRY=0,0
EXIT=9,7
OUTPUT_FILE=out.txt
PERFECT=false

SEED=7
"""


def write(tmp_path: Path, text: str) -> str:
    """Write a config file and return its path."""
    path = tmp_path / "config.txt"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_valid_file(tmp_path: Path) -> None:
    config = Config.from_file(write(tmp_path, VALID))
    assert config.width == 10
    assert config.height == 8
    assert config.entry == (0, 0)
    assert config.exit == (9, 7)
    assert config.output_file == "out.txt"
    assert config.perfect is False
    assert config.seed == 7


def test_seed_is_optional(tmp_path: Path) -> None:
    text = VALID.replace("SEED=7", "")
    assert Config.from_file(write(tmp_path, text)).seed is None


def test_missing_file() -> None:
    with pytest.raises(ConfigError):
        Config.from_file("/does/not/exist.txt")


@pytest.mark.parametrize("bad, replacement", [
    ("WIDTH=10", ""),                 # missing key
    ("WIDTH=10", "WIDTH"),            # no '='
    ("WIDTH=10", "WIDTH=abc"),        # not an int
    ("WIDTH=10", "WIDTH=0"),          # too small
    ("ENTRY=0,0", "ENTRY=0"),         # bad coordinates
    ("ENTRY=0,0", "ENTRY=a,b"),       # non numeric coordinates
    ("PERFECT=false", "PERFECT=no"),  # bad boolean
    ("SEED=7", "SEED=x"),             # bad seed
    ("OUTPUT_FILE=out.txt", "OUTPUT_FILE="),
])
def test_invalid_values(tmp_path: Path, bad: str, replacement: str) -> None:
    with pytest.raises(ConfigError):
        Config.from_file(write(tmp_path, VALID.replace(bad, replacement)))
