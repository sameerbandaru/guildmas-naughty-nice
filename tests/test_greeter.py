import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from greeter import farewell, greet  # noqa: E402


def test_greet():
    assert greet("Ada") == "Happy Guildmas, Ada!"


def test_greet_rejects_blank():
    try:
        greet("  ")
    except ValueError:
        return
    raise AssertionError("expected ValueError for blank name")


def test_farewell():
    assert farewell("Ada") == "See you next Guildmas, Ada."
