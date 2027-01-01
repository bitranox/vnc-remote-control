---
name: vnc-remote-control
description: Use when you must drive a remote machine, VM, or GUI/TUI program over VNC/RFB - sending keystrokes and clicks and reading the screen with OCR - because the target has no network, SSH, agent, or API. Covers Proxmox/hypervisor VM consoles (first boot before networking, or a VM that will never have a network), legacy line-of-business GUIs and dated installers that are only a window, and old TUI apps driven by keypresses. Nothing is installed on the target - it needs only a VNC/RFB server, which a Proxmox VM console already exposes on the host. Driven with the `vnc-remote-control` CLI (PyPI).
---

# Driving a remote machine over VNC (vnc-remote-control)

Drive a target's screen over plain VNC/RFB with the `vnc-remote-control` CLI: type text, press
named keys, click, screenshot, and OCR. It is a pure **client** - nothing runs on the target, no
agent, no service, no open port, nothing in its process list. The control happens entirely through
a VNC/RFB server the target already exposes.

## When to use

- **A target with no network.** A Proxmox/hypervisor VM that is not on the network yet (or never
  will be) is still driveable through its VNC console - the same screen as the web UI. Ideal for
  first-boot setup where you configure networking before the guest can reach anything.
- **No footprint wanted.** Operate a machine with nothing installed or visible on it.
- **VNC is the only door.** Remote admin where VNC is the one reachable interface.
- **Legacy GUI software** with no API/CLI/accessibility tree - only a window. Read it with OCR,
  click by label. Legacy UIs rarely move, so coordinates stay stable.
- **Old TUI programs** that you operate purely by keypresses (`type` + `key`); the target needs only
  a VNC server, which Proxmox provides out of the box.

## Step 0: install the tool, then use it (on YOUR control box only, never the target)

This skill installs `vnc-remote-control` and then drives it. First make sure the CLI and tesseract
are present on the machine you drive FROM (never on the target):

```bash
# the CLI - persistent on PATH via uv; installs it, or upgrades an older install
uv tool install --upgrade --managed-python --python 3.15 --exclude-newer "7 days" --exclude-newer-package "vnc-remote-control=false" --exclude-newer-package "btx-lib-mail=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" vnc-remote-control
# tesseract: `ocr` and `click-text` need it (OCR is how you find what to click); the rest runs without
command -v tesseract >/dev/null || sudo apt-get install -y tesseract-ocr   # macOS: brew install tesseract | Windows: choco install tesseract
```

Do not skip the install because `vnc-remote-control` is already on PATH: that keeps whatever
release was installed, and this skill describes the latest one. An older install lacks options
documented here and stops with `No such option '--us-shift'`; `vnc-remote-control --version`
shows what you have.

`--exclude-newer "7 days"` is a cooldown: a dependency released less than a week ago is skipped. The
`--exclude-newer-package` options exempt the tool and its author's own libraries from it, and uv
brings Python 3.15 along.
Keep the line whole: without the exemptions uv can install an older release.

For a one-off without a persistent install, `uvx` runs it with the same options; `ocr` and
`click-text` still need tesseract:

```bash
uvx --managed-python --python 3.15 --exclude-newer "7 days" --exclude-newer-package "vnc-remote-control=false" --exclude-newer-package "btx-lib-mail=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" vnc-remote-control@latest --port 5901 key enter
```

Then drive the target with the commands below.

## Commands

Every command in this table needs `--port`; `--host` defaults to `127.0.0.1`. Its `--help`
(`vnc-remote-control key --help`) and the CLI's other commands (`info`, `config`, the email
commands) run without it.

| Command                                       | Does                                                                                            |
|-----------------------------------------------|-------------------------------------------------------------------------------------------------|
| `type "text" [--enter] [--us-shift]`          | Type a literal string into the focused field (`--enter` adds Return; `--us-shift`: see below)   |
| `key <name>`                                  | Press one named key: `enter`, `tab`, `esc`, arrows, `f1`-`f12`; `key --help` lists them all     |
| `click X Y`                                   | Left-click at an absolute framebuffer pixel                                                     |
| `screenshot out.png [--mark X,Y] [--grid 50]` | Write the native-resolution PNG; prints `resolution: WxH`; optional crosshair / coordinate grid |
| `ocr [--grep PATTERN]`                        | List on-screen words with their click centers and confidence                                    |
| `click-text "PATTERN"`                        | Click the first on-screen word matching the pattern                                             |

```bash
vnc-remote-control --port 5901 screenshot g.png --grid 50
vnc-remote-control --host 192.0.2.10 --port 5901 click-text "Next"
vnc-remote-control --port 5901 type "chkdsk c: /f" --enter
```

## The driving loop (how to click the right pixel every time)

RFB pointer coordinates are **absolute framebuffer pixels - the same pixels as a native-resolution
screenshot.** This tool never scales, so a coordinate read off the screenshot is the exact click
coordinate. (Past "wrong pixel" failures came from reading coordinates off a scaled image.)

1. **Capture and look.** `screenshot out.png` - view it at NATIVE size (do not let the viewer downscale).
2. **Read coordinates directly** off `out.png` - there is no scale factor to undo.
3. **Verify before committing:** `screenshot out.png --mark X,Y` and check the crosshair lands on target (`--grid 50` adds a ruler).
4. **Prefer clicking by label** over guessing pixels: `ocr --grep "Sign"` then `click <cx> <cy>`, or one-shot `click-text "Sign"`. The pattern (a regular expression, case ignored) is searched inside ONE word at a time (`"Log"` also finds `Logout`, `"^Log$"` does not), so for a label of several words pass one of them: `"Sign in"` never matches. `click-text` clicks the first match on the screen; when `ocr --grep` lists several, `click` the right one's center. `click-text` only sees text OCR can read - low-contrast or placeholder hints (a faint greyed-out search box), icons, and untitled controls are missed and it fails; fall back to reading the pixel off the screenshot and `click X Y`.
5. **Focus, then type.** A freshly opened window/field often does NOT have keyboard focus. Click into the text field first, THEN `type`. Skipping the click is the #1 reason typed text seems to vanish.

## Gotchas

- **Focus before typing** (see step 5). If text vanishes: screenshot, click the field, type again.
- **Keyboard layout is server-side, not yours.** You pass the text you want; the client sends each
  character's X11 keysym, never a key position, and a tab in the text presses Tab. Your own laptop
  layout is irrelevant. An ordinary X VNC server (measured with TigerVNC) needs no `--us-shift` and
  takes any character this way: umlauts, Cyrillic, Greek, Hebrew and Chinese all arrive. A server
  that looks keysyms up in a key table of its own can drop a character without an error, so
  `screenshot` after typing any non-Latin character. A layout-aware server (openvmm with a
  keyboard layout set; on Proxmox the ovm shim takes it from the VM's `keyboard:` key) maps keysyms
  to the guest layout. If wrong
  characters land on such a server, its layout is misconfigured - fix it there, never compensate per
  keystroke on the client.
- **QEMU's own VNC server needs `type --us-shift`.** The console of a plain Proxmox VM is QEMU's
  VNC, which turns a keysym into the scancode of its key in the VM's keymap (`keyboard:`, default
  en-us) but presses no Shift for it: `type 'x@A2Z|'` lands as `x2A2Z\` (letters keep their case,
  shifted symbols lose Shift). `--us-shift` holds Shift_L around every character a US keyboard
  types with Shift, and the same text then lands intact. Leave it off for openvmm, which presses
  Shift itself, and for any layout-aware server, where an extra Shift would change the character. The guest's own keyboard layout must
  match the VM's keymap: a German guest layout under the default en-us keymap turns `-` into `ss`,
  so pick U.S. English in an installer driven this way. All of this was measured with the default
  en-us keymap; whether `--us-shift` fits a VM with another `keyboard:` value is untested.
- **Sluggish guests drop fast input.** Slow it down with an option BEFORE the command:
  `vnc-remote-control --port 5901 --delay-scale 2 type "hello"` multiplies every delay, and
  `--set vnc.key_up_gap=0.2` in the same place sets one gap in seconds (keys: `key_down_hold`,
  `key_up_gap`, `click_move_gap`, `click_hold`, `click_release_gap`).
- **Nothing happened, or an error? READ the screen before re-sending input - ROOT-CAUSE it.** When a
  click/keystroke seems to have no effect or the flow stops, `screenshot` + `ocr` FIRST and act on what
  the screen ACTUALLY says (an error dialog, a validation message, a progress indicator, a greyed-out or
  relabeled button). Never blind-retry: if the first click DID land, the same coordinates may now hit a
  DIFFERENT control (re-firing an installer, dismissing an unread error), and on a laggy guest an
  "unchanged" screenshot is weak evidence. Only when two screenshots a few seconds apart show a genuinely
  identical, idle screen is "dropped input" the diagnosis - then retry ONCE with increased delays and
  re-read the screen.
- **A Windows UAC consent prompt is keyboard-only.** Clicks may not register on a Windows guest
  while keys do. Press Tab or Left until the Ja/Yes button is outlined, `screenshot` to confirm,
  then Space: Enter fires the default No. A black framebuffer can be display power-save with the
  prompt still up, and one click wakes it.
- **A VNC console is a flaky external resource** - it can freeze, drop, or lag mid-session. Verify the
  screen state before acting on it, and never assume a keystroke landed. While it does not answer,
  repeat only `screenshot`, which changes nothing: bound each try (`timeout 30 ...` on Linux), wait
  5, 10, 15 and 20 seconds between the tries, and after the fifth failed try stop and report the
  console as gone.
  Once a picture comes back, read it before you send any input, and re-send only as the rule above
  allows.

## Authentication

- **None security** (an openvmm console on localhost) needs nothing. A plain Proxmox QEMU VM's console
  asks for a VNC password instead: see "Proxmox / no-network VMs".
- **VNC password:** pass it via the `VNC_REMOTE_CONTROL_PASSWORD` env var (which `--password` reads by
  default), NOT on the command line - a password in argv is visible in `ps`. TLS/VeNCrypt and Apple
  Remote Desktop auth are not supported.

```bash
VNC_REMOTE_CONTROL_PASSWORD=secret vnc-remote-control --port 5901 key enter
```

## Proxmox / no-network VMs

The VM's console is a VNC/RFB server on the host. Reach it directly, or SSH-tunnel to the console
port with `ssh -N -L <local-port>:127.0.0.1:<console-port> <user>@<host>`, then point the client at
`127.0.0.1:<local-port>` (`-N` because no remote command is wanted, and binding the forward to the
host's loopback keeps the console off its network).

`openvmm` without a keyboard layout setting presses the keys of a US keyboard, Shift included: only
ASCII arrives, and the guest must use the US layout. One with a layout set (`openvmm --help` lists
`--vnc-keyboard-layout` if it has the option) is a layout-aware target: the letters and common signs
of the guest's own layout, a non-US one included, type reliably. A rare sign (capital sharp s, bullet, lira or rouble sign) can
be dropped even when the layout has it, and so can any character the layout lacks: take a
`screenshot` after typing one.

A plain Proxmox QEMU VM is different in three ways:

- **Its console is a unix socket**, `/var/run/qemu-server/<vmid>.vnc`, not a TCP port. Forward a
  local port to it: `ssh -N -L 127.0.0.1:<local-port>:/var/run/qemu-server/<vmid>.vnc root@<node>`.
- **It requires VNC password auth.** Keep the password in a file on the machine you drive from,
  outside any repository (mode 600, at most 8 characters: VNC authentication reads no more), set
  it in QEMU's monitor and keep it from expiring. `printf` is a shell builtin, so the password
  never shows in a process list, and `$(cat ...)` drops a trailing newline, so the two monitor
  commands stay on their own lines:

  ```bash
  printf 'set_password vnc %s\nexpire_password vnc never\n' "$(cat pw.txt)" \
    | ssh root@<node> 'qm monitor <vmid>' >/dev/null 2>&1
  VNC_REMOTE_CONTROL_PASSWORD="$(cat pw.txt)" vnc-remote-control --port <local-port> \
    type --us-shift 'root@pam' --enter
  ```

  Send ALL of the monitor's output to `/dev/null`: `qm monitor` echoes every line it reads back
  after its `qm>` prompt, so the password is in its stdout, and a filter such as
  `grep -v '^qm>'` still lets it through. Judge the result by the client's login instead. The
  client takes the same password through its environment variable. Without
  `expire_password` the login fails with "VNC authentication failed". Delete the file when done.
  Opening the VM's console in the Proxmox web UI sets a new password and replaces yours, so set it
  again when authentication suddenly starts failing mid-session. It lives only in the running QEMU
  process and is gone at the next VM start.
- **It is not layout-aware:** with the default en-us keymap, type with `--us-shift` (see Gotchas).

## VMware Workstation VMs

VMware Workstation has its own VNC server, switched on per VM in the VM's `.vmx` file. Edit the file
while the VM is powered off:

```text
RemoteDisplay.vnc.enabled = "TRUE"
RemoteDisplay.vnc.port = "<port>"
RemoteDisplay.vnc.password = "<password>"
```

At power-on VMware replaces the password line with a hashed `RemoteDisplay.vnc.key`. The server's
keymap is US (whether `type` needs `--us-shift` there is untested), and it listens on every
interface, so firewall the port and reach it through an SSH tunnel
(`ssh -N -L 127.0.0.1:<local-port>:127.0.0.1:<port> <user>@<host>`). A headless Windows guest
booting from an EFI ISO stops at "Press any key to boot from CD or DVD": right after `vmrun start`,
send `vnc-remote-control --port <local-port> key space` once a second until a screenshot shows the
installer.
