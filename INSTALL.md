# Installing vnc-remote-control

Install it on the machine you work on, never on the machines you control. It connects to their VNC
port over the network or through an SSH tunnel. It runs on Linux, Windows and macOS. Back to the
[README](README.md).

## Install or update uv

uv installs the program and the Python it needs. Install it first.

Linux and macOS:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

You already have uv? Update it:

```bash
uv self update
```

If that answers "Self-update is only available for uv binaries installed via the standalone
installation scripts", a package manager installed uv. Update it there, for example with
`brew upgrade uv` or `winget upgrade astral-sh.uv`.

## Install vnc-remote-control

It supports Python 3.10, 3.11, 3.12, 3.13, 3.14 and 3.15. You do not need to install Python yourself,
uv brings 3.15 along:

```bash
uv tool install --managed-python --python 3.15 --exclude-newer "7 days" --exclude-newer-package "vnc-remote-control=false" --exclude-newer-package "btx-lib-mail=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" vnc-remote-control
```

This installs the program in an environment of its own and adds the command `vnc-remote-control`. The
same command is also there as `vnc_remote_control`. The options are there for a reason:

- `--managed-python --python 3.15` takes uv's own Python 3.15, whatever Python the machine has.
- `--exclude-newer "7 days"` is a cooldown. uv skips every release younger than 7 days, for all
  packages the program needs. That leaves time to find and remove a hijacked release before it reaches
  you.
- `--exclude-newer-package "NAME=false"` exempts vnc-remote-control and the packages of the same author
  from the cooldown, so a new release is available at once.

If the shell does not find `vnc-remote-control` afterwards, run this and open a new terminal:

```bash
uv tool update-shell
```

Check the installation:

```bash
vnc-remote-control --version
```

### Try it without installing

```bash
uvx --managed-python --python 3.15 --exclude-newer "7 days" --exclude-newer-package "vnc-remote-control=false" --exclude-newer-package "btx-lib-mail=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" vnc-remote-control@latest --help
```

Put the options and the command you want in place of `--help`.

## Install tesseract

`ocr` and `click-text` read the screen with [tesseract](https://github.com/tesseract-ocr/tesseract).
Without it they stop with an error. All other commands work without it.

```bash
# Debian and Ubuntu
sudo apt-get install tesseract-ocr
# macOS
brew install tesseract
# Windows
choco install tesseract
```

Check that it is found:

```bash
tesseract --version
```

## Use it as a library

A new project with uv's own Python 3.15:

```bash
uv init --managed-python --python 3.15 myproject
```

Add the cooldown to its `pyproject.toml`:

```toml
[tool.uv]
exclude-newer = "7 days"
exclude-newer-package = { vnc-remote-control = false, btx-lib-mail = false, lib-cli-exit-tools = false, lib-layered-config = false, lib-log-rich = false }
python-preference = "only-managed"
```

Then, in the project folder:

```bash
uv add vnc-remote-control
```

[Python API](docs/library.md) shows what you can import.

## Update

```bash
uv tool upgrade vnc-remote-control
```

The Python version and the cooldown you installed with are kept. If it says "Nothing to upgrade" but
there is a newer release, the program was installed with an older Python. Run the
[install line](#install-vnc-remote-control) again, it replaces the installation.

## Uninstall

```bash
uv tool uninstall vnc-remote-control
```

Configuration files you created stay in place. [Configuration](CONFIG.md#file-locations) lists where
they are.
