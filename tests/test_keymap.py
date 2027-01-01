"""Tests for the character keysyms and the named-key table."""

from __future__ import annotations

import string

import pytest

from vnc_remote_control.domain import keymap


@pytest.mark.os_agnostic
def test_a_printable_latin_1_character_is_its_own_code_point() -> None:
    """X11 numbers the printable Latin-1 characters like Unicode does."""
    for code_point in [*range(0x20, 0x7F), *range(0xA0, 0x100)]:
        assert keymap.char_keysym(chr(code_point)) == code_point


@pytest.mark.os_agnostic
@pytest.mark.parametrize(
    ("code_point", "keysym"),
    [
        pytest.param(0x0142, 0x01B3, id="latin-2-l-with-stroke"),
        pytest.param(0x0159, 0x01F8, id="latin-2-r-with-caron"),
        pytest.param(0x0127, 0x02B1, id="latin-3-h-with-stroke"),
        pytest.param(0x0131, 0x02B9, id="latin-3-dotless-i"),
        pytest.param(0x0101, 0x03E0, id="latin-4-a-with-macron"),
        pytest.param(0x0153, 0x13BD, id="latin-9-oe"),
        pytest.param(0x0178, 0x13BE, id="latin-9-y-with-diaeresis"),
        pytest.param(0x0436, 0x06D6, id="cyrillic-zhe"),
        pytest.param(0x0416, 0x06F6, id="cyrillic-capital-zhe"),
        pytest.param(0x0452, 0x06A1, id="cyrillic-serbian-dje"),
        pytest.param(0x0491, 0x06AD, id="cyrillic-ukrainian-ghe"),
        pytest.param(0x2116, 0x06B0, id="numero-sign"),
        pytest.param(0x03C3, 0x07F2, id="greek-sigma"),
        pytest.param(0x03C2, 0x07F3, id="greek-final-sigma"),
        pytest.param(0x03A3, 0x07D2, id="greek-capital-sigma"),
        pytest.param(0x03AC, 0x07B1, id="greek-alpha-with-tonos"),
        pytest.param(0x2013, 0x0AAA, id="en-dash"),
        pytest.param(0x201E, 0x0AFE, id="low-double-quote"),
        pytest.param(0x2192, 0x08FD, id="right-arrow"),
        pytest.param(0x20AC, 0x20AC, id="euro"),
    ],
)
def test_a_character_with_a_keysym_of_its_own_uses_it(code_point: int, keysym: int) -> None:
    """Values from X11's keysymdef.h; a server may know only these for the character."""
    assert keymap.char_keysym(chr(code_point)) == keysym


@pytest.mark.os_agnostic
@pytest.mark.parametrize("code_point", [0x017F, 0x05D0, 0x1E9E, 0x6F22, 0x1F600], ids=hex)
def test_any_other_character_uses_the_unicode_keysym(code_point: int) -> None:
    """X11 reserves 0x01000000 plus the code point for characters beyond its own sets."""
    assert keymap.char_keysym(chr(code_point)) == 0x01000000 + code_point


@pytest.mark.os_agnostic
def test_a_tab_is_the_tab_key() -> None:
    """A tab in a text presses the same key as the name ``tab``."""
    assert keymap.char_keysym("\t") == keymap.NAMED_KEYS["tab"]


@pytest.mark.os_agnostic
def test_no_two_characters_share_a_keysym() -> None:
    """A wrong table entry would type one character as another."""
    keysyms = [keymap.char_keysym(chr(code_point)) for code_point in range(0x3000)]

    assert len(set(keysyms)) == len(keysyms)


@pytest.mark.os_agnostic
def test_named_keys_cover_common_keys() -> None:
    """The named-key table maps the keys the CLI advertises."""
    assert keymap.NAMED_KEYS["enter"] == keymap.RETURN
    assert keymap.NAMED_KEYS["backspace"] == keymap.BACKSPACE
    for name in ("tab", "esc", "up", "down", "left", "right", "f8"):
        assert name in keymap.NAMED_KEYS


@pytest.mark.os_agnostic
def test_needs_us_shift_covers_uppercase_and_shifted_symbols() -> None:
    """Every character on a shifted US key needs Shift; its unshifted twin does not."""
    for ch in string.ascii_uppercase + '~!@#$%^&*()_+{}|:"<>?':
        assert keymap.needs_us_shift(ch), ch
    for ch in string.ascii_lowercase + string.digits + r"`-=[]\;',./ ":
        assert not keymap.needs_us_shift(ch), ch


@pytest.mark.os_agnostic
def test_needs_us_shift_is_false_beyond_ascii() -> None:
    """A character with no US key gets no Shift; the server decides what it does."""
    assert not keymap.needs_us_shift("ä")
    assert not keymap.needs_us_shift("Ä")
