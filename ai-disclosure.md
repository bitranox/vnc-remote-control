# AI disclosure

An honest account of the role AI played in this repository. For the general
position behind it, see [ai-stance.md](ai-stance.md).

## Summary

The maintainer ([bitranox](https://github.com/bitranox)) designed, directed, and
verified this project. An AI coding assistant (Anthropic's Claude, via the Claude
Code CLI) was a tool used to speed up the routine work, always under the
maintainer's direction and review. Every decision, and the final result, are the
maintainer's. The history is in this repository's git log.

## What the maintainer drove

- **Set the goal and the approach.** Build a remote-control client for a VNC/RFB
  server that an LLM can use to drive a guest: type, press keys, click, screenshot,
  and find what to click. Build it on the house CLI-application skeleton so it
  shares the project family's standard layout, exit handling, configuration, and
  logging, with the VNC logic carried as its own domain and commands.
- **Made the design decisions.** Two calls shape the whole tool. First, the
  keyboard model: the server owns the layout, so the client sends literal keysyms
  and never reverse-maps characters or juggles AltGr. A layout-aware server such as
  openvmm maps each keysym to the guest layout. Second, the coordinate model: never
  scale anything, so a pixel read off a native-resolution screenshot is the exact
  pixel to click. That second decision came directly out of real "wrong pixel"
  failures caused by reading coordinates off a downscaled image.
- **Decided what the tool should and shouldn't do.** Keep the RFB protocol in the
  standard library (sockets and struct), write screenshots as PNG with Pillow, and
  use OCR (`ocr`, `click-text`) so an LLM can click by label instead of guessing
  pixels. Support None and VNC-password security with raw encoding, so it works
  against any VNC/RFB server.
- **Verified it against a live server.** What counts as "correct" here is that a
  typed string lands in the right field and a click lands on the right pixel of a
  real guest. That was checked by running the tool against a live VNC/RFB server,
  not assumed from the code.
- **Settled the later questions too.** `type --us-shift` holds Shift for the
  characters a US keyboard types with it, because QEMU's own VNC server presses no
  Shift for a keysym; it is an option, since a layout-aware server needs no help.
  The delay between events can be set in the `[vnc]` configuration section, for slow
  guests. Dependencies are locked in `uv.lock` and taken only when they are a week
  old, with the project's own libraries exempt. JSON values are parsed with
  pydantic-core, because orjson has no free-threaded build and carried unpatched
  advisories.
- **Reviews all code by hand**, always, and maintains and answers for the result.

## Where AI helped

Under that direction, the assistant did the legwork: drafting the RFB client
(`rfb.py`, including the handshake, the raw-encoding framebuffer decode, and the
PNG output through Pillow), the keysym map, the tesseract TSV parsing (`ocr.py`), and
the VNC command surface (`adapters/cli/commands/vnc.py`) that plugs into the house
CLI skeleton (clean architecture with domain, application, adapters, and
composition layers; rich-click; `lib_cli_exit_tools` for exit handling). It also
wrote the unit tests, doctests, docs, and the Claude Code skill. The maintainer checked and accepted all
of it rather than taking it on trust.

## What is checked, and what is not

CI runs every night and on request. It tests Python 3.10 to 3.15 on Ubuntu and
Windows, and the newest of them on macOS: ruff, pyright in strict mode, import-linter,
bandit, pip-audit, and pytest with the doctests and a coverage floor of 80 percent. It
also installs the built wheel with pipx and uv and runs the Quickstart notebook. CodeQL
scans the code once a week.

The automated tests do not talk to a VNC server. They check the bytes the client sends
and how it reads the answers against a scripted socket
([tests/test_rfb.py](tests/test_rfb.py)), the OCR parsing against sample output of
tesseract ([tests/test_ocr.py](tests/test_ocr.py)), and the commands with a stand-in for
the client ([tests/test_cli_vnc.py](tests/test_cli_vnc.py)). Three tests send real mail;
they run only on request and need an SMTP server.

## What this means for you

Judge it the way you'd judge any other code. Try it against your own server before you
rely on it, above all the OCR and the characters your guest's keyboard layout needs.
Issues and pull requests are welcome.

## Checking it yourself

- The VNC client is [rfb.py](src/vnc_remote_control/adapters/rfb.py), the OCR parsing
  [ocr.py](src/vnc_remote_control/adapters/ocr.py), the key names
  [keymap.py](src/vnc_remote_control/domain/keymap.py).
- The architecture is described in
  [module_reference.md](docs/systemdesign/module_reference.md), every change in
  [CHANGELOG.md](CHANGELOG.md).
- `make test` runs the checks and all tests except the three that send mail. It needs no
  guest.

## License

MIT, see [LICENSE](LICENSE).
