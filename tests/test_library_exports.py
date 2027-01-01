"""The package root offers every part of the OCR path."""

from __future__ import annotations

import pytest

import vnc_remote_control
from vnc_remote_control.adapters import ocr


@pytest.mark.os_agnostic
@pytest.mark.parametrize(
    "name", ["Word", "filter_words", "first_match", "parse_tsv", "run_tesseract_tsv", "tesseract_available"]
)
def test_the_ocr_functions_come_from_the_package_root(name: str) -> None:
    """A library user finds text on a screenshot without importing an adapter module."""
    assert name in vnc_remote_control.__all__
    assert getattr(vnc_remote_control, name) is getattr(ocr, name)
