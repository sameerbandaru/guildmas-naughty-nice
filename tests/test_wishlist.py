import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wishlist import add_wish  # noqa: E402


def test_appends_new_wish():
    assert add_wish(["bike"], "kite") == ["bike", "kite"]


def test_trims_whitespace():
    assert add_wish([], "  kite \n") == ["kite"]


def test_ignores_duplicates():
    assert add_wish(["kite"], "  kite ") == ["kite"]


def test_preserves_order_and_first_casing():
    wishlist = add_wish(["Kite", "bike"], " Kite")
    add_wish(wishlist, "bike")
    add_wish(wishlist, "drum")
    assert wishlist == ["Kite", "bike", "drum"]


def test_ignores_blank():
    assert add_wish(["kite"], "   ") == ["kite"]
    assert add_wish([], "") == []
