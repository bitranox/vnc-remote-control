# Python API

How to use `vnc_remote_control` from your own Python code. Back to the [README](../README.md).
[Installation](../INSTALL.md#use-it-as-a-library) shows how to add it to a project.

## Example

Take a screenshot, find a word with tesseract, click it and type:

```python
from vnc_remote_control import RfbClient, RfbError, first_match, parse_tsv, run_tesseract_tsv

try:
    with RfbClient("127.0.0.1", 5901) as client:
        width, height = client.screenshot("screen.png")
        print(f"{width}x{height}")

        tsv = run_tesseract_tsv("screen.png")
        word = first_match(parse_tsv(tsv), "next") if tsv else None
        if tsv is None:
            print("tesseract is missing or failed")
        elif word is None:
            print("the word is not on the screen")
        else:
            client.click(word.cx, word.cy)
            client.type_text("hello")
            client.press("enter")
            print(f"clicked {word.text} at {word.cx},{word.cy}")
except (RfbError, OSError) as exc:
    print(f"VNC failed: {exc}")
```

With the word "Next" on an 800x600 screen this prints:

```text
800x600
clicked Next at 275,15
```

## `RfbClient`

```python
RfbClient(
    host: str,
    port: int,
    timeout: float = 15.0,
    password: str | None = None,
    timings: RfbTimings | None = None,
)
```

A connection to one VNC server. Use it in a `with` block, which connects at the start and always closes
the connection. Creating the object does not connect yet.

`timeout` is the number of seconds to wait for each answer of the server. `password` is used when the
server asks for a VNC password. `timings` are the pauses between events, see
[`RfbTimings`](#rfbtimings). The library does not read the configuration files for them.

After connecting, `width` and `height` hold the size of the screen in pixels.

| Method                                                                                                         | What it does                                                                                                                             |
|----------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------|
| `connect() -> None`                                                                                            | Connects and logs in. The `with` block calls it                                                                                          |
| `close() -> None`                                                                                              | Closes the connection. The `with` block calls it                                                                                         |
| `screenshot(out_path: str, mark: tuple[int, int] \| None = None, grid: int \| None = None) -> tuple[int, int]` | Saves the screen as a PNG and returns its width and height. `mark` draws a crosshair, `grid` a line every N pixels                       |
| `capture() -> bytearray`                                                                                       | Returns the screen as raw RGB, 3 bytes per pixel, row by row                                                                             |
| `click(x: int, y: int) -> None`                                                                                | Left click at a pixel. `ValueError` for a position outside the screen, before anything is sent                                           |
| `type_text(text: str, *, us_shift: bool = False) -> None`                                                      | Types the text. A line break is sent as Enter. `us_shift` is explained under [Which characters arrive](usage.md#which-characters-arrive) |
| `press(name: str) -> None`                                                                                     | Presses a named key, see [the names](usage.md#key). An unknown name raises `ValueError`                                                  |
| `tap(keysym: int) -> None`                                                                                     | Presses and releases the key with this X11 keysym                                                                                        |

### Errors

| Exception    | When                                                                                                                                                         |
|--------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `RfbError`   | The login failed, the server offers no supported login, it closed the connection or sent something unexpected, or you are not connected                      |
| `OSError`    | The server cannot be reached (`ConnectionRefusedError`, `socket.gaierror`), it does not answer in time (`TimeoutError`), or the screenshot cannot be written |
| `ValueError` | `press` does not know the key name, `click` is outside the screen, or an `RfbTimings` pause is out of range                                                  |

`RfbError` is a plain `Exception`, not an `OSError`, so catch both.

## `RfbTimings`

```python
RfbTimings(
    key_down_hold: float = 0.05,
    key_up_gap: float = 0.09,
    click_move_gap: float = 0.1,
    click_hold: float = 0.12,
    click_release_gap: float = 0.2,
)
```

The pauses in seconds: how long a key is held, the gap after it, the gap between moving and clicking, how
long the button is held, and the gap after the click. The object cannot be
changed. A pause that is not between 0 and 3600 raises `ValueError`.
`scaled(factor: float) -> RfbTimings` returns a copy with every pause multiplied:

```python
from vnc_remote_control import RfbClient, RfbTimings

slow = RfbClient("127.0.0.1", 5901, timings=RfbTimings().scaled(2))
```

## Words on the screen

- `tesseract_available() -> bool` tells whether the program `tesseract` is installed.
- `run_tesseract_tsv(png_path: str) -> str | None` runs tesseract on a picture and returns its TSV output,
  or `None` when tesseract is missing or failed.
- `parse_tsv(tsv: str, min_confidence: float = 40.0) -> list[Word]` reads the TSV output of tesseract.
  Words with this confidence or less are left out. Text that is not such output gives an empty list.
- `filter_words(words: list[Word], pattern: str) -> list[Word]` returns the words that match the regular
  expression. Upper and lower case do not matter. Each word is compared alone, so a pattern with a space
  never matches. A pattern that is no valid regular expression is searched for as plain text.
- `first_match(words: list[Word], pattern: str) -> Word | None` returns the first of them, or `None`.
- `Word` has `text`, `left`, `top`, `width`, `height` and `conf`, and the position to click as `cx` and
  `cy`. `format_line() -> str` gives the line that the command `ocr` prints.

## Drawing on a picture

Both change a [Pillow](https://python-pillow.org/) image in RGB mode in place and return nothing:

- `draw_crosshair(image: Image.Image, x: int, y: int) -> None` draws a magenta crosshair through a pixel.
- `draw_grid(image: Image.Image, step: int) -> None` draws a faint line every `step` pixels. With 0 or
  less it does nothing.

## Keys and configuration

- `char_keysym(ch: str) -> int` returns the number that is sent for a character, its X11 keysym. For Latin-1
  that is the Unicode code point.
- `get_config(*, profile: str | None = None, start_dir: str | None = None, dotenv_path: str | None = None)
  -> Config` reads the [configuration](../CONFIG.md) the way the command line does.
- `print_info() -> None` prints what `vnc-remote-control info` prints.
- `build_greeting() -> str` and `CANONICAL_GREETING` are the text of the `hello` command.
