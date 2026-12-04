"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.color import get_colors
from salt.utils.textformat import TextFormat


def test_regression_single_color_keeps_reset():
    colors = get_colors("RED")
    assert str(colors["ENDC"]) == str(TextFormat("reset"))


def test_preservation_default_and_disabled():
    colors = get_colors("RED")
    assert str(colors["GREEN"]) == str(TextFormat("red"))
    assert str(get_colors()["ENDC"]) == str(TextFormat("reset"))
    assert set(get_colors(False).values()) == {""}
