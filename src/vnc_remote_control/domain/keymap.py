"""Keysym constants for a VNC/RFB server.

This client behaves like a standard VNC client and sends the X11 keysym of each
character, never a key position. The RFB server maps each KeyEvent keysym to the
guest's configured keyboard layout server-side. A layout-aware server such as
openvmm does this for the characters of its layout (its --vnc-keyboard-layout
flag selects it; on Proxmox the ovm shim derives it from the VM's ``keyboard:``
key). There is no client-side reverse map and no AltGr juggling.

A Latin-1 character's keysym is its Unicode code point. Further alphabets have
keysyms of their own, older than Unicode, and every other character is
``0x01000000`` plus its code point. Where a character has an older keysym, X11
makes that one its name, and it is the one to send: an X server takes both forms,
while a server with fixed key tables may know only the older one.

QEMU's own VNC server (the console of a plain Proxmox VM) is not layout-aware in
that way: it turns a keysym into the US scancode of its key but presses no Shift,
so '@' lands as '2' and 'A' as 'a'. For such a server the client must hold Shift
itself, the way a person at a US keyboard does; :func:`needs_us_shift` says which
characters need it. That is opt-in: on a layout-aware server an extra Shift would
change what the server types.

This module holds the named-key table and the mapping from characters to keysyms.
It does no socket I/O.
"""

from __future__ import annotations

from typing import Final

#: X11 keysym for the Return key.
RETURN = 0xFF0D
#: X11 keysym for the Backspace key.
BACKSPACE = 0xFF08
#: X11 keysym for the left Shift key.
SHIFT_L = 0xFFE1

#: X11 keysym for the Tab key.
TAB = 0xFF09

#: X11's offset for the keysym of a character that has no older one.
_UNICODE_KEYSYM_BASE: Final = 0x01000000
#: First code point past Latin-1. Below it a keysym equals its code point.
_LATIN_1_END: Final = 0x100

#: First keysym of each Latin block whose order is that of an ISO 8859 part. A
#: character in two parts belongs to the first one listed.
_ISO_8859_BLOCKS: Final = ((0x100, "iso8859_2"), (0x200, "iso8859_3"), (0x300, "iso8859_4"))

#: Keysyms in no codec's order, from X11's keysymdef.h: the first keysym of a run,
#: then the code points of that keysym and the ones after it. Cyrillic is 0x06xx,
#: Greek 0x07xx, signs 0x08xx and 0x0Axx, the rest of Latin-9 0x13xx.
_KEYSYM_RUNS: Final = {
    0x06A1: "0452 0453 0451 0454 0455 0456 0457 0458 0459 045A 045B 045C 0491 045E 045F 2116",
    0x06B1: "0402 0403 0401 0404 0405 0406 0407 0408 0409 040A 040B 040C 0490 040E 040F 044E",
    0x06C1: "0430 0431 0446 0434 0435 0444 0433 0445 0438 0439 043A 043B 043C 043D 043E 043F",
    0x06D1: "044F 0440 0441 0442 0443 0436 0432 044C 044B 0437 0448 044D 0449 0447 044A 042E",
    0x06E1: "0410 0411 0426 0414 0415 0424 0413 0425 0418 0419 041A 041B 041C 041D 041E 041F",
    0x06F1: "042F 0420 0421 0422 0423 0416 0412 042C 042B 0417 0428 042D 0429 0427 042A",
    0x07A1: "0386 0388 0389 038A 03AA",
    0x07A7: "038C 038E 03AB",
    0x07AB: "038F",
    0x07AE: "0385 2015",
    0x07B1: "03AC 03AD 03AE 03AF 03CA 0390 03CC 03CD 03CB 03B0 03CE",
    0x07C1: "0391 0392 0393 0394 0395 0396 0397 0398 0399 039A 039B 039C 039D 039E 039F 03A0",
    0x07D1: "03A1 03A3",
    0x07D4: "03A4 03A5 03A6 03A7 03A8 03A9",
    0x07E1: "03B1 03B2 03B3 03B4 03B5 03B6 03B7 03B8 03B9 03BA 03BB 03BC 03BD 03BE 03BF 03C0",
    0x07F1: "03C1 03C3 03C2 03C4 03C5 03C6 03C7 03C8 03C9",
    0x08BC: "2264 2260 2265",
    0x08C2: "221E",
    0x08D6: "221A",
    0x08DE: "2227 2228",
    0x08FB: "2190 2191 2192 2193",
    0x0AA9: "2014 2013",
    0x0AAE: "2026",
    0x0AC3: "215B 215C 215D 215E",
    0x0AC9: "2122",
    0x0AD0: "2018 2019 201C 201D",
    0x0AD5: "2030",
    0x0AF1: "2020",
    0x0AFD: "201A 201E",
    0x13BC: "0152 0153 0178",
    0x20AC: "20AC",
}

#: Characters typed with Shift on a US keyboard: the uppercase letters and the
#: symbols on the shifted half of the digit and punctuation keys.
_US_SHIFTED = frozenset('ABCDEFGHIJKLMNOPQRSTUVWXYZ~!@#$%^&*()_+{}|:"<>?')

#: Named keys addressable by the ``key`` subcommand. Values are X11 keysyms.
NAMED_KEYS: dict[str, int] = {
    "enter": RETURN,
    "return": RETURN,
    "backspace": BACKSPACE,
    "tab": TAB,
    "esc": 0xFF1B,
    "escape": 0xFF1B,
    "space": 0x0020,
    "delete": 0xFFFF,
    "del": 0xFFFF,
    "home": 0xFF50,
    "end": 0xFF57,
    "pageup": 0xFF55,
    "pagedown": 0xFF56,
    "up": 0xFF52,
    "down": 0xFF54,
    "left": 0xFF51,
    "right": 0xFF53,
    "f1": 0xFFBE,
    "f2": 0xFFBF,
    "f3": 0xFFC0,
    "f4": 0xFFC1,
    "f5": 0xFFC2,
    "f6": 0xFFC3,
    "f7": 0xFFC4,
    "f8": 0xFFC5,
    "f9": 0xFFC6,
    "f10": 0xFFC7,
    "f11": 0xFFC8,
    "f12": 0xFFC9,
}


def _older_keysyms() -> dict[str, int]:
    """Return the characters beyond Latin-1 that have a keysym older than Unicode."""
    keysyms: dict[str, int] = {}
    for first, codec in _ISO_8859_BLOCKS:
        # "replace" keeps a byte the part does not define in its place, so that
        # the characters after it keep their keysyms.
        upper_half = bytes(range(0xA0, 0x100)).decode(codec, errors="replace")
        for offset, ch in enumerate(upper_half, start=0xA0):
            if ord(ch) >= _LATIN_1_END and ch != "\N{REPLACEMENT CHARACTER}":
                keysyms.setdefault(ch, first + offset)
    for first, code_points in _KEYSYM_RUNS.items():
        for keysym, code_point in enumerate(code_points.split(), start=first):
            keysyms[chr(int(code_point, 16))] = keysym
    return keysyms


_OLDER_KEYSYMS: Final = _older_keysyms()


def char_keysym(ch: str) -> int:
    """Return the X11 keysym for ``ch``.

    The server maps this keysym to the guest's keyboard layout, so no
    client-side translation is needed.

    >>> char_keysym("a") == ord("a")
    True
    >>> hex(char_keysym("\\N{CYRILLIC SMALL LETTER ZHE}"))
    '0x6d6'
    >>> hex(char_keysym("\\N{GRINNING FACE}"))
    '0x101f600'
    >>> char_keysym("\\t") == NAMED_KEYS["tab"]
    True
    """
    if ch == "\t":
        return TAB
    code_point = ord(ch)
    if code_point < _LATIN_1_END:
        return code_point
    return _OLDER_KEYSYMS.get(ch, _UNICODE_KEYSYM_BASE + code_point)


def needs_us_shift(ch: str) -> bool:
    """Return whether ``ch`` is typed with Shift held on a US keyboard.

    A character with no key on a US keyboard returns False: the client adds no
    Shift and leaves it to the server.

    >>> needs_us_shift("@"), needs_us_shift("2"), needs_us_shift("A"), needs_us_shift("a")
    (True, False, True, False)
    """
    return ch in _US_SHIFTED
