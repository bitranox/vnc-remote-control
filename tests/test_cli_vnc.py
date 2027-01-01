"""CLI stories for the VNC subcommands (no live VNC server needed)."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from vnc_remote_control.adapters import cli as cli_mod
from vnc_remote_control.adapters import ocr
from vnc_remote_control.adapters.cli.commands import vnc as vnc_cmd
from vnc_remote_control.adapters.config.vnc import build_rfb_timings
from vnc_remote_control.adapters.rfb import RfbError
from vnc_remote_control.composition import build_production
from vnc_remote_control.domain import keymap
from vnc_remote_control.domain.timing import RfbTimings

if TYPE_CHECKING:
    from collections.abc import Callable

    from click.testing import CliRunner
    from lib_layered_config import Config


class _FakeClient:
    """A stand-in RfbClient that records clicks and fakes a screenshot."""

    last_click: tuple[int, int] | None = None

    last_timings: object = None

    def __init__(self, host: str, port: int, password: str | None = None, timings: object = None) -> None:
        self.host = host
        self.port = port
        self.password = password
        type(self).last_timings = timings

    def __enter__(self) -> _FakeClient:
        return self

    def __exit__(self, *_exc: object) -> None:
        return None

    def screenshot(
        self,
        out_path: str,
        mark: tuple[int, int] | None = None,
        grid: int | None = None,
    ) -> tuple[int, int]:
        return 1024, 768

    def click(self, x: int, y: int) -> None:
        type(self).last_click = (x, y)


def _two_words(_host: str, _port: int, _password: str | None, _min_confidence: float) -> list[ocr.Word]:
    return [
        ocr.Word("Start", 100, 200, 60, 20, 95.0),
        ocr.Word("Cancel", 300, 400, 80, 24, 90.0),
    ]


def _one_word(_host: str, _port: int, _password: str | None, _min_confidence: float) -> list[ocr.Word]:
    return [ocr.Word("Start", 0, 0, 10, 10, 95.0)]


def _tesseract_absent() -> bool:
    return False


@pytest.mark.os_agnostic
def test_type_without_port_is_usage_error(managed_traceback_state: None) -> None:
    """A VNC command without --port is a usage error with a nonzero exit."""
    assert cli_mod.main(["type", "hello"], services_factory=build_production) != 0


@pytest.mark.os_agnostic
def test_unknown_subcommand_is_rejected(managed_traceback_state: None) -> None:
    """A subcommand the CLI does not define is a usage error."""
    assert cli_mod.main(["--port", "5901", "detect-layout"], services_factory=build_production) != 0


@pytest.mark.os_agnostic
def test_type_sends_text(monkeypatch: pytest.MonkeyPatch, managed_traceback_state: None) -> None:
    """type sends literal text and never touches tesseract."""
    typed: list[tuple[str, bool]] = []

    class _TypingClient(_FakeClient):
        def type_text(self, text: str, *, us_shift: bool = False) -> None:
            typed.append((text, us_shift))

        def press(self, name: str) -> None:
            return None

    monkeypatch.setattr(vnc_cmd, "RfbClient", _TypingClient)
    assert cli_mod.main(["--port", "5901", "type", "a:|"], services_factory=build_production) == 0
    assert cli_mod.main(["--port", "5901", "type", "chkdsk c: /f", "--enter"], services_factory=build_production) == 0
    assert cli_mod.main(["--port", "5901", "type", "--us-shift", "a@A"], services_factory=build_production) == 0
    assert typed == [("a:|", False), ("chkdsk c: /f", False), ("a@A", True)]


@pytest.mark.os_agnostic
def test_screenshot_prints_resolution_line(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    managed_traceback_state: None,
    tmp_path: object,
) -> None:
    """screenshot prints a parseable ``resolution: WxH`` line on stdout."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    out_file = str(tmp_path / "shot.png")  # type: ignore[operator]
    rc = cli_mod.main(["--port", "5901", "screenshot", out_file], services_factory=build_production)
    assert rc == 0
    assert "resolution: 1024x768" in capsys.readouterr().out


@pytest.mark.os_agnostic
def test_click_text_clicks_match_center(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    managed_traceback_state: None,
) -> None:
    """click-text finds the matching word and clicks its box center."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    monkeypatch.setattr(vnc_cmd, "_ocr_words", _two_words)
    _FakeClient.last_click = None

    rc = cli_mod.main(["--port", "5901", "click-text", "cancel"], services_factory=build_production)
    assert rc == 0
    assert _FakeClient.last_click == (340, 412)
    assert 'clicked "Cancel" at (340,412)' in capsys.readouterr().out


@pytest.mark.os_agnostic
def test_click_text_no_match_returns_nonzero(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    managed_traceback_state: None,
) -> None:
    """click-text exits 1 when nothing matches, without printing a bare ``SystemExit: 1``."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    monkeypatch.setattr(vnc_cmd, "_ocr_words", _one_word)
    assert cli_mod.main(["--port", "5901", "click-text", "missing"], services_factory=build_production) == 1
    err = capsys.readouterr().err
    assert "no on-screen text matched 'missing'" in err
    assert "SystemExit" not in err


@pytest.mark.os_agnostic
def test_ocr_missing_tesseract_errors(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    managed_traceback_state: None,
) -> None:
    """ocr errors with a clear "tesseract is required" message when it is absent."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    monkeypatch.setattr(ocr, "tesseract_available", _tesseract_absent)
    rc = cli_mod.main(["--port", "5901", "ocr"], services_factory=build_production)
    assert rc != 0
    assert "tesseract is required" in capsys.readouterr().err


@pytest.mark.os_agnostic
def test_key_presses_named_key(monkeypatch: pytest.MonkeyPatch, managed_traceback_state: None) -> None:
    """key presses the named key on the guest."""
    pressed: list[str] = []

    class _PressClient(_FakeClient):
        def press(self, name: str) -> None:
            pressed.append(name)

    monkeypatch.setattr(vnc_cmd, "RfbClient", _PressClient)
    assert cli_mod.main(["--port", "5901", "key", "enter"], services_factory=build_production) == 0
    assert pressed == ["enter"]


@pytest.mark.os_agnostic
def test_click_clicks_pixel(monkeypatch: pytest.MonkeyPatch, managed_traceback_state: None) -> None:
    """click sends a left-button click at the given pixel."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    _FakeClient.last_click = None
    assert cli_mod.main(["--port", "5901", "click", "640", "480"], services_factory=build_production) == 0
    assert _FakeClient.last_click == (640, 480)


@pytest.mark.os_agnostic
def test_ocr_lists_words(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    managed_traceback_state: None,
) -> None:
    """ocr prints one parseable line per recognized word."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    monkeypatch.setattr(vnc_cmd, "_ocr_words", _two_words)
    rc = cli_mod.main(["--port", "5901", "ocr"], services_factory=build_production)
    assert rc == 0
    out = capsys.readouterr().out
    assert "130 210 60x20 conf=95 Start" in out
    assert "340 412 80x24 conf=90 Cancel" in out


@pytest.mark.os_agnostic
def test_parse_xy_accepts_pair_and_rejects_malformed() -> None:
    """The --mark callback parses X,Y and rejects bad input."""
    import rich_click as click

    assert vnc_cmd._parse_xy(None, None, None) is None  # type: ignore[arg-type]
    assert vnc_cmd._parse_xy(None, None, "12,34") == (12, 34)  # type: ignore[arg-type]
    with pytest.raises(click.BadParameter):
        vnc_cmd._parse_xy(None, None, "12")  # type: ignore[arg-type]


_TSV_SAMPLE = (
    "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n"
    "5\t1\t1\t1\t1\t1\t100\t200\t60\t20\t95\tStart\n"
    "5\t1\t1\t1\t1\t2\t300\t400\t80\t24\t90\tCancel\n"
)


def _tesseract_present() -> bool:
    return True


def _fake_tsv(_png_path: str) -> str | None:
    return _TSV_SAMPLE


@pytest.mark.os_agnostic
def test_ocr_words_screenshots_then_parses(monkeypatch: pytest.MonkeyPatch) -> None:
    """_ocr_words captures via the client, runs tesseract, and returns parsed words."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    monkeypatch.setattr(ocr, "tesseract_available", _tesseract_present)
    monkeypatch.setattr(ocr, "run_tesseract_tsv", _fake_tsv)
    words = vnc_cmd._ocr_words("127.0.0.1", 5901, None, ocr.DEFAULT_MIN_CONFIDENCE)  # type: ignore[reportPrivateUsage]
    assert [w.text for w in words] == ["Start", "Cancel"]


class _WritingClient(_FakeClient):
    """A stand-in RfbClient whose screenshot writes the file, as the real one does."""

    def screenshot(
        self,
        out_path: str,
        mark: tuple[int, int] | None = None,
        grid: int | None = None,
    ) -> tuple[int, int]:
        Path(out_path).write_bytes(b"screen content")
        return 1024, 768


class _BreakingClient(_WritingClient):
    """A stand-in RfbClient that fails after part of the screenshot was written."""

    def screenshot(
        self,
        out_path: str,
        mark: tuple[int, int] | None = None,
        grid: int | None = None,
    ) -> tuple[int, int]:
        super().screenshot(out_path, mark, grid)
        raise RfbError("connection closed")


def _tsv_of_existing_file(png_path: str) -> str | None:
    """Tesseract stand-in that, like the real one, needs the screenshot to be there."""
    assert Path(png_path).read_bytes() == b"screen content"
    return _TSV_SAMPLE


def _tesseract_fails(_png_path: str) -> str | None:
    return None


@pytest.fixture
def ocr_temp_dir(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Send temp files to an empty directory, with tesseract reported as present."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    monkeypatch.setattr(ocr, "tesseract_available", _tesseract_present)
    return tmp_path


@pytest.mark.os_agnostic
def test_ocr_leaves_no_screenshot_behind(monkeypatch: pytest.MonkeyPatch, ocr_temp_dir: Path) -> None:
    """The screenshot can show private data, so OCR removes it when done."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _WritingClient)
    monkeypatch.setattr(ocr, "run_tesseract_tsv", _tsv_of_existing_file)
    words = vnc_cmd._ocr_words("127.0.0.1", 5901, None, ocr.DEFAULT_MIN_CONFIDENCE)  # type: ignore[reportPrivateUsage]
    assert [w.text for w in words] == ["Start", "Cancel"]
    assert list(ocr_temp_dir.iterdir()) == []


@pytest.mark.os_agnostic
def test_ocr_leaves_no_screenshot_when_tesseract_fails(monkeypatch: pytest.MonkeyPatch, ocr_temp_dir: Path) -> None:
    """A failed tesseract run is reported and still removes the screenshot."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _WritingClient)
    monkeypatch.setattr(ocr, "run_tesseract_tsv", _tesseract_fails)
    with pytest.raises(RfbError, match="tesseract run failed"):
        vnc_cmd._ocr_words("127.0.0.1", 5901, None, ocr.DEFAULT_MIN_CONFIDENCE)  # type: ignore[reportPrivateUsage]
    assert list(ocr_temp_dir.iterdir()) == []


@pytest.mark.os_agnostic
def test_ocr_leaves_no_screenshot_when_the_capture_fails(monkeypatch: pytest.MonkeyPatch, ocr_temp_dir: Path) -> None:
    """A connection lost during the screenshot leaves no partial file either."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _BreakingClient)
    with pytest.raises(RfbError, match="connection closed"):
        vnc_cmd._ocr_words("127.0.0.1", 5901, None, ocr.DEFAULT_MIN_CONFIDENCE)  # type: ignore[reportPrivateUsage]
    assert list(ocr_temp_dir.iterdir()) == []


def _close(actual: float, expected: float) -> bool:
    """Float comparison helper (pytest.approx is only partially typed)."""
    return abs(actual - expected) < 1e-9


@pytest.mark.os_agnostic
def test_default_timings_are_unscaled(monkeypatch: pytest.MonkeyPatch, managed_traceback_state: None) -> None:
    """Without --delay-scale, the client gets the configured default timings."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    _FakeClient.last_timings = None
    assert cli_mod.main(["--port", "5901", "click", "1", "2"], services_factory=build_production) == 0
    timings = _FakeClient.last_timings
    assert isinstance(timings, RfbTimings)
    assert _close(timings.key_down_hold, 0.05)


@pytest.mark.os_agnostic
def test_delay_scale_scales_every_timing(monkeypatch: pytest.MonkeyPatch, managed_traceback_state: None) -> None:
    """--delay-scale multiplies every event delay before the client is built."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    _FakeClient.last_timings = None
    rc = cli_mod.main(["--port", "5901", "--delay-scale", "2", "click", "1", "2"], services_factory=build_production)
    assert rc == 0
    timings = _FakeClient.last_timings
    assert isinstance(timings, RfbTimings)
    assert _close(timings.key_down_hold, 0.10)
    assert _close(timings.click_release_gap, 0.40)


@pytest.mark.os_agnostic
def test_build_rfb_timings_reads_vnc_section(config_factory: Callable[[dict[str, Any]], Config]) -> None:
    """build_rfb_timings reads the [vnc] section and falls back to defaults."""
    config = config_factory({"vnc": {"key_down_hold": 0.5, "click_hold": 0.3}})
    timings = build_rfb_timings(config)
    assert _close(timings.key_down_hold, 0.5)
    assert _close(timings.click_hold, 0.3)
    # Unspecified keys keep the tuned defaults.
    assert _close(timings.key_up_gap, 0.09)


@pytest.mark.os_agnostic
@pytest.mark.parametrize(
    "value",
    ["-1", "abc", "inf", "nan", "1e300"],
    ids=["not-positive", "not-a-number", "infinite", "nan", "longer-than-an-hour"],
)
def test_an_invalid_vnc_setting_refuses_with_exit_78_and_one_line(
    cli_runner: CliRunner, monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """A bad ``[vnc]`` value names its key on one line and exits 78, like the other sections."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)

    result = cli_runner.invoke(
        cli_mod.cli, ["--port", "5901", "--set", f"vnc.key_up_gap={value}", "click", "1", "2"], obj=build_production
    )

    assert result.exit_code == 78, result.output
    refusals = [line for line in result.stderr.splitlines() if line.startswith("Error: ")]
    assert len(refusals) == 1, result.stderr
    assert refusals[0].startswith("Error: vnc.key_up_gap: "), result.stderr
    assert "errors.pydantic.dev" not in result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.os_agnostic
@pytest.mark.parametrize("port", ["-1", "0", "65536"])
def test_a_port_outside_the_tcp_range_is_a_usage_error(
    cli_runner: CliRunner, monkeypatch: pytest.MonkeyPatch, port: str
) -> None:
    """TCP ports run from 1 to 65535; anything else is refused before connecting."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    _FakeClient.last_click = None

    result = cli_runner.invoke(cli_mod.cli, ["--port", port, "click", "1", "2"], obj=build_production)

    assert result.exit_code == 2, result.output
    assert "--port" in result.stderr
    assert _FakeClient.last_click is None


@pytest.mark.os_agnostic
@pytest.mark.parametrize("port", ["1", "65535"])
def test_the_ends_of_the_tcp_range_are_accepted(
    cli_runner: CliRunner, monkeypatch: pytest.MonkeyPatch, port: str
) -> None:
    """Both end values are real ports."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    result = cli_runner.invoke(cli_mod.cli, ["--port", port, "click", "1", "2"], obj=build_production)
    assert result.exit_code == 0, result.output


@pytest.mark.os_agnostic
@pytest.mark.parametrize("scale", ["-1", "nan", "inf", "-inf", "1e300"])
def test_an_unusable_delay_scale_is_a_usage_error(
    cli_runner: CliRunner, monkeypatch: pytest.MonkeyPatch, scale: str
) -> None:
    """A pause nobody can wait for would fail between key-down and key-up and leave the key held."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    _FakeClient.last_click = None

    result = cli_runner.invoke(
        cli_mod.cli, ["--port", "5901", "--delay-scale", scale, "click", "1", "2"], obj=build_production
    )

    assert result.exit_code == 2, result.output
    assert "--delay-scale" in result.stderr
    assert _FakeClient.last_click is None


@pytest.mark.os_agnostic
def test_delay_scale_zero_sends_without_pauses(cli_runner: CliRunner, monkeypatch: pytest.MonkeyPatch) -> None:
    """Zero means no pauses at all, which a fast guest can take."""
    monkeypatch.setattr(vnc_cmd, "RfbClient", _FakeClient)
    result = cli_runner.invoke(
        cli_mod.cli, ["--port", "5901", "--delay-scale", "0", "click", "1", "2"], obj=build_production
    )
    assert result.exit_code == 0, result.output
    assert _FakeClient.last_timings == RfbTimings(0, 0, 0, 0, 0)


def _flattened(text: str) -> str:
    """Help text with rich-click's box characters removed and whitespace collapsed."""
    boxless = "".join(" " if 0x2500 <= ord(char) <= 0x257F else char for char in text)
    return " ".join(boxless.split())


@pytest.mark.os_agnostic
def test_key_help_lists_every_named_key(cli_runner: CliRunner) -> None:
    """``key --help`` names exactly the keys the client accepts, in the keymap's order."""
    result = cli_runner.invoke(cli_mod.cli, ["key", "--help"], obj=build_production)

    assert result.exit_code == 0, result.output
    help_text = _flattened(result.output)
    assert "Key names: " in help_text, help_text
    listed = help_text.split("Key names: ", 1)[1].split(".", 1)[0]
    assert listed.split(", ") == list(keymap.NAMED_KEYS), help_text
