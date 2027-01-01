# vnc-remote-control

<!-- Badges -->
[![CI](https://github.com/bitranox/vnc-remote-control/actions/workflows/default_cicd_public.yml/badge.svg)](https://github.com/bitranox/vnc-remote-control/actions/workflows/default_cicd_public.yml)
[![CodeQL](https://github.com/bitranox/vnc-remote-control/actions/workflows/codeql.yml/badge.svg)](https://github.com/bitranox/vnc-remote-control/actions/workflows/codeql.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/bitranox/vnc-remote-control/blob/main/LICENSE)
[![Open in Codespaces](https://img.shields.io/badge/Codespaces-Open-blue?logo=github&logoColor=white&style=flat-square)](https://codespaces.new/bitranox/vnc-remote-control?quickstart=1)
[![PyPI](https://img.shields.io/pypi/v/vnc-remote-control.svg)](https://pypi.org/project/vnc-remote-control/)
[![PyPI - Downloads](https://img.shields.io/pypi/dm/vnc-remote-control.svg)](https://pypi.org/project/vnc-remote-control/)
[![Code Style: Ruff](https://img.shields.io/badge/Code%20Style-Ruff-46A3FF?logo=ruff&labelColor=000)](https://docs.astral.sh/ruff/)
[![codecov](https://codecov.io/gh/bitranox/vnc-remote-control/branch/main/graph/badge.svg)](https://codecov.io/gh/bitranox/vnc-remote-control/tree/main)
[![security: bandit](https://img.shields.io/badge/security-bandit-yellow.svg)](https://github.com/PyCQA/bandit)
[![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-blue.svg)](https://deepwiki.com/bitranox/vnc-remote-control)

Some machines can only be reached through their screen: a VM that has no network yet, an old program
that is nothing but a window, a server whose console is a VNC port. A person clicks through them by
hand. A script or an AI agent is stuck.

`vnc-remote-control` does that work from the command line. It takes a screenshot, reads the text on it,
clicks, and types, over the VNC server the machine or its hypervisor already offers. Nothing is
installed on the machine you control.

## What you can use it for

- Set up a VM before it has a network, through its
  [Proxmox or other hypervisor console](https://github.com/bitranox/vnc-remote-control/blob/main/docs/usage.md#consoles-of-virtual-machines).
- Let an AI agent operate a desktop: it [looks at the screen, clicks and checks the
  result](https://github.com/bitranox/vnc-remote-control/blob/main/docs/usage.md#let-an-ai-agent-drive-the-screen).
- Run old desktop software and installers that have no command line and no API, by
  [clicking on the words on the screen](https://github.com/bitranox/vnc-remote-control/blob/main/docs/usage.md#click-text).
- Script the same steps in Python with the [library](https://github.com/bitranox/vnc-remote-control/blob/main/docs/library.md).

## What it does

- `screenshot` saves the screen as a PNG, if you want with a grid or a crosshair on it.
- `ocr` lists the words on the screen and where to click them, `click-text` clicks one of them.
- `click`, `type` and `key` send a left click, text, or a single key.

A pixel in the screenshot is the same pixel for a click. The picture is never scaled.

Know these limits before you try it:

- It connects to servers without a password or with a VNC password. TLS, VeNCrypt and Apple Remote
  Desktop logins are not supported, and the connection is not encrypted. Use an SSH tunnel outside
  your own network.
- `ocr` and `click-text` need the program [tesseract](https://github.com/bitranox/vnc-remote-control/blob/main/INSTALL.md#install-tesseract).
- The VNC server turns the typed characters into key presses. On a plain QEMU or Proxmox console, use
  [`type --us-shift`](https://github.com/bitranox/vnc-remote-control/blob/main/docs/usage.md#which-characters-arrive).
- There is no right click, double click, drag or key combination such as Ctrl+C.

## Quick start

Install it with [uv](https://docs.astral.sh/uv/), on the machine you work on:

```bash
uv tool install --managed-python --python 3.15 --exclude-newer "7 days" --exclude-newer-package "vnc-remote-control=false" --exclude-newer-package "btx-lib-mail=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" vnc-remote-control
```

uv brings Python along. It skips releases younger than 7 days, so that a hijacked package is likely to
be found before it reaches you. [Installation](https://github.com/bitranox/vnc-remote-control/blob/main/INSTALL.md) explains every option, and how to install
uv and tesseract.

Take a screenshot of the VNC server on port 5901 of this machine (`--host` names another one):

```bash
vnc-remote-control --port 5901 screenshot screen.png
```

```text
[14:28:20][INFO]: Capturing framebuffer screenshot
resolution: 800x600
wrote screen.png (800x600)
```

Then click a word on that screen and type into the field:

```bash
vnc-remote-control --port 5901 click-text "Next"
vnc-remote-control --port 5901 type "hello" --enter
```

## Claude Code skill

The repository ships a skill that teaches Claude Code to drive a screen with this program: look first,
click by word, check the result, and what differs on Proxmox and VMware consoles. Install it in Claude
Code:

```text
/plugin marketplace add bitranox/vnc-remote-control
/plugin install vnc-remote-control@vnc-remote-control
```

## Documentation

- [Installation](https://github.com/bitranox/vnc-remote-control/blob/main/INSTALL.md)
- [Command line](https://github.com/bitranox/vnc-remote-control/blob/main/docs/usage.md)
- [Python API](https://github.com/bitranox/vnc-remote-control/blob/main/docs/library.md)
- [Configuration](https://github.com/bitranox/vnc-remote-control/blob/main/CONFIG.md)
- [Changelog](https://github.com/bitranox/vnc-remote-control/blob/main/CHANGELOG.md)
- [Security policy](https://github.com/bitranox/vnc-remote-control/blob/main/SECURITY.md)
- [AI stance](https://github.com/bitranox/vnc-remote-control/blob/main/ai-stance.md)
- [AI disclosure](https://github.com/bitranox/vnc-remote-control/blob/main/ai-disclosure.md)
- [Contributing](https://github.com/bitranox/vnc-remote-control/blob/main/CONTRIBUTING.md)
- [Development](https://github.com/bitranox/vnc-remote-control/blob/main/DEVELOPMENT.md)
- [Module reference](https://github.com/bitranox/vnc-remote-control/blob/main/docs/systemdesign/module_reference.md)

Explore the code: [architecture diagram](https://gitdiagram.com/bitranox/vnc-remote-control) (GitDiagram),
[ask questions about it](https://deepwiki.com/bitranox/vnc-remote-control) (DeepWiki). Both are made by AI of third
parties and may contain errors.

## License

MIT, see [LICENSE](https://github.com/bitranox/vnc-remote-control/blob/main/LICENSE).
