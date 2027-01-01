# Command line

How to use the `vnc-remote-control` command. Back to the [README](../README.md).

```text
vnc-remote-control [GLOBAL OPTIONS] COMMAND [COMMAND OPTIONS] [ARGUMENTS]
```

The server and the password are global options, so they come before the command:

```bash
vnc-remote-control --host 192.0.2.10 --port 5901 key enter
```

`vnc-remote-control COMMAND --help` (or `-h`) prints the options of one command.

## Commands at a glance

| Command                                               | What it does                                         |
|-------------------------------------------------------|------------------------------------------------------|
| [`screenshot`](#screenshot)                           | Save the screen as a PNG file                        |
| [`ocr`](#ocr)                                         | List the words on the screen and where to click them |
| [`click-text`](#click-text)                           | Click the first word that matches                    |
| [`click`](#click)                                     | Left click at a pixel                                |
| [`type`](#type)                                       | Type a text                                          |
| [`key`](#key)                                         | Press one named key                                  |
| [`config`](#configuration-commands)                   | Show the configuration in use                        |
| [`config-deploy`](#configuration-commands)            | Write the configuration files to where they are read |
| [`config-generate-examples`](#configuration-commands) | Write example configuration files to a folder        |
| [`send-email`](#email-commands)                       | Send an email through your SMTP server               |
| [`send-notification`](#email-commands)                | Send a short plain-text email                        |
| [`info`](#other-commands)                             | Show name, version and homepage of the installation  |
| [`logdemo`](#other-commands)                          | Show what the log output looks like                  |
| [`hello`](#other-commands), [`fail`](#other-commands) | Test that a call succeeds, or fails                  |

## Global options

| Option                          | Default     | What it does                                                                                    |
|---------------------------------|-------------|-------------------------------------------------------------------------------------------------|
| `--host TEXT`                   | `127.0.0.1` | The VNC server                                                                                  |
| `--port INTEGER`                | none        | Its TCP port, 1 to 65535. The six screen commands need it                                       |
| `--password TEXT`               | none        | The VNC password. Better: the variable `VNC_REMOTE_CONTROL_PASSWORD`, see [Password](#password) |
| `--delay-scale FLOAT`           | `1.0`       | Multiplies every pause between key and mouse events, see [Slow guests](#slow-guests)            |
| `--set SECTION.KEY=VALUE`       | none        | Overrides one configuration setting for this call. Can be given several times                   |
| `--profile TEXT`                | none        | Reads the configuration of a [named profile](../CONFIG.md#profiles)                             |
| `--env-file FILE`               | none        | Reads this `.env` file instead of searching the folders above                                   |
| `--traceback`, `--no-traceback` | off         | Shows the full Python traceback on an error                                                     |
| `--version`                     |             | Prints the version                                                                              |
| `-h`, `--help`                  |             | Prints the help                                                                                 |

## Screen commands

`screenshot`, `ocr`, `click-text`, `click`, `type` and `key` connect to the server, do one thing and
disconnect. Results go to stdout. Log lines and messages such as `typed` go to stderr. To switch off
the log lines, add `--set lib_log_rich.console_level=WARNING`.

### `screenshot`

```text
vnc-remote-control --port PORT screenshot [--mark X,Y] [--grid N] OUTFILE
```

Saves the screen in its own resolution as a PNG, whatever the file name ends with, and prints the size
on stdout:

```text
resolution: 800x600
```

An existing file is overwritten. The folder must exist.

| Option       | What it does                                                                  |
|--------------|-------------------------------------------------------------------------------|
| `--mark X,Y` | Draws a crosshair through this pixel, to check a position before you click it |
| `--grid N`   | Draws a faint line every N pixels, as a ruler                                 |

Both are drawn into the file only. The guest does not see them.

### `ocr`

```text
vnc-remote-control --port PORT ocr [--grep PATTERN] [--min-confidence N]
```

Reads the screen with [tesseract](../INSTALL.md#install-tesseract) and prints one line per word:

```text
28 17 49x20 conf=90 Sign
81 15 22x16 conf=96 in
171 15 75x16 conf=96 Cancel
275 15 49x16 conf=97 Next
```

The columns are the X and Y of the middle of the word, its size, how sure tesseract is (0 to 100), and
the word. X and Y are what `click` needs.

| Option               | Default | What it does                                                                                                                                           |
|----------------------|---------|--------------------------------------------------------------------------------------------------------------------------------------------------------|
| `--grep PATTERN`     | none    | Lists only words that match. A regular expression, upper and lower case do not matter. A pattern that is no valid expression is searched as plain text |
| `--min-confidence N` | `40.0`  | Leaves out words with this confidence or less                                                                                                          |

The pattern is compared with one word at a time. `--grep "Sign in"` finds nothing, because `Sign` and
`in` are two words. Search for `Sign`. If nothing matches, the output is empty and the exit code is
still 0.

### `click-text`

```text
vnc-remote-control --port PORT click-text [--min-confidence N] PATTERN
```

Finds the first word that matches, as `ocr --grep` does, clicks its middle and says so on stdout:

```text
clicked "Cancel" at (171,15)
```

If no word matches, nothing is clicked and the exit code is 1. `--min-confidence` is the same as for
`ocr`. Icons and pale text are often not recognised. Take the position from a screenshot then, and use
`click`.

### `click`

```text
vnc-remote-control --port PORT click X Y
```

A left click. `0 0` is the top left corner. X and Y are pixels of the unscaled screenshot.
A position outside the screen is refused with exit code 22.

### `type`

```text
vnc-remote-control --port PORT type [--enter] [--us-shift] TEXT
```

Types the text into whatever has the keyboard focus. A line break in the text is sent as Enter,
a tab as the Tab key.

| Option       | What it does                                                                                                          |
|--------------|-----------------------------------------------------------------------------------------------------------------------|
| `--enter`    | Presses Enter afterwards                                                                                              |
| `--us-shift` | Holds Shift for the characters that need it on a US keyboard, see [Which characters arrive](#which-characters-arrive) |

If the text does not show up, the field had no focus. That is common right after a window has opened.
Click into the field first, then type.

### `key`

```text
vnc-remote-control --port PORT key NAME
```

Presses and releases one key. The names are `enter`, `return`, `backspace`, `tab`, `esc`, `escape`,
`space`, `delete`, `del`, `home`, `end`, `pageup`, `pagedown`, `up`, `down`, `left`, `right` and `f1` to
`f12`. Upper and lower case do not matter. Key combinations such as Ctrl+C are not possible.

## Password

A server without a password needs nothing. For a VNC password, set the variable
`VNC_REMOTE_CONTROL_PASSWORD`. Put the password in a file only you can read:

```bash
VNC_REMOTE_CONTROL_PASSWORD="$(cat ~/vnc-password.txt)" vnc-remote-control --port 5901 key enter
```

`--password` does the same, but every user of the machine can then read it in the process list. A VNC
password counts only up to its 8th character.

VNC does not encrypt the connection. Outside your own network, go through an SSH tunnel and use its
local end as the server:

```bash
ssh -N -L 127.0.0.1:5901:127.0.0.1:5901 user@host.example
```

TLS, VeNCrypt and Apple Remote Desktop logins are not supported.

## Slow guests

A busy or old guest can miss keys and clicks that come too fast. Make every pause longer, here twice as
long:

```bash
vnc-remote-control --port 5901 --delay-scale 2 type "slow guest"
```

Or change a single pause. The values are seconds, greater than 0 and at most 3600:

```bash
vnc-remote-control --port 5901 --set vnc.key_up_gap=0.2 type "hi"
```

[Configuration](../CONFIG.md#the-vnc-section-event-timing) lists the five pauses and how to keep a
value for all calls. `--delay-scale` is applied on top: 0 sends without pauses, and a pause may not end up
longer than an hour.

## Which characters arrive

The program sends the character you want, not the key. The VNC server turns it into a key press of the
guest. Your own keyboard layout plays no part, but the server's does.

- **A server that knows the guest's layout:** tell it the same layout the guest uses. If wrong characters
  appear, correct the setting of the server.
- **openvmm** presses the keys of a US keyboard, Shift included, unless it has a keyboard layout setting.
  The guest must use the US layout then, and only ASCII characters arrive. Do not use `--us-shift` with it.
- **QEMU's own VNC server**, which is the console of a plain Proxmox VM: it presses the right key but
  not Shift, so `x@A2Z|` arrives as `x2A2Z\`. Add `--us-shift`:

  ```bash
  vnc-remote-control --port 5901 type --us-shift 'root@pam' --enter
  ```

  This is tested with QEMU's default keymap, en-us. The guest must use the US layout as well. Do not use
  `--us-shift` with a server that knows the layout, it would change the characters.

An X server takes any character: accented, Cyrillic, Greek, Hebrew and Chinese letters all arrived on a
TigerVNC test server. A server with a fixed key table drops a character that is not in it, and the program
is not told. Take a screenshot after typing anything unusual.

## Consoles of virtual machines

The console of a VM is a VNC server on the host, so it works before the guest has a network.

**Proxmox (QEMU).** The console is a unix socket on the node, and it asks for a password. Forward a local
port to it:

```bash
ssh -N -L 127.0.0.1:5901:/var/run/qemu-server/VMID.vnc root@NODE
```

Set a password of at most 8 characters in the monitor of the VM (`qm monitor VMID` on the node):

```text
set_password vnc PASSWORD
expire_password vnc never
```

Then use `--port 5901` with that password, and `type --us-shift`. The password is gone after the next
start of the VM, and opening the console in the web interface replaces it.

**VMware Workstation.** While the VM is off, add this to its `.vmx` file:

```text
RemoteDisplay.vnc.enabled = "TRUE"
RemoteDisplay.vnc.port = "5901"
RemoteDisplay.vnc.password = "PASSWORD"
```

This server listens on every network interface. Block the port in the firewall and use an SSH tunnel.

## Let an AI agent drive the screen

An agent that can run commands and look at pictures can operate the guest. It works in a loop:

1. **Look.** `screenshot screen.png`, and view the picture unscaled. A position read from a scaled picture
   is wrong.
2. **Find the target.** `ocr --grep Cancel` gives the position of a word. For an icon, read the position
   from the picture and check it with `screenshot screen.png --mark X,Y`.
3. **Act.** `click-text Cancel` or `click X Y`. To fill in a field, click it first, then use `type`.
4. **Look again** before the next step. If nothing changed, read the screen before you repeat the click.
   The first one may have worked, and the same position may now be another button.

The [Claude Code skill](https://github.com/bitranox/vnc-remote-control#claude-code-skill) teaches Claude
this loop.

## Configuration commands

[Configuration](../CONFIG.md) describes the files, the variables and the order in which they count.

| Command                    | Options                                                                                                                                                                 |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `config`                   | `--format human` (default) or `json`, `--section TEXT` for one section, `--profile TEXT`                                                                                |
| `config-deploy`            | `--target app`, `host` or `user` (required, can be repeated), `--force`, `--profile TEXT`, `--permissions` or `--no-permissions`, `--dir-mode TEXT`, `--file-mode TEXT` |
| `config-generate-examples` | `--destination DIRECTORY` (required), `--force`                                                                                                                         |

## Email commands

Both send through the SMTP server from the `[email]` section of the configuration. They are there for
scripts, for example to report that an installation has finished.

```bash
vnc-remote-control send-notification --to admin@example.com --subject "Setup" --message "finished"
```

| Option                                                                | Command             | What it does                                            |
|-----------------------------------------------------------------------|---------------------|---------------------------------------------------------|
| `--subject TEXT`                                                      | both                | Subject, required                                       |
| `--message TEXT`                                                      | `send-notification` | The text, required                                      |
| `--body TEXT`, `--body-html TEXT`                                     | `send-email`        | The plain-text and the HTML text                        |
| `--attachment PATH`                                                   | `send-email`        | A file to attach. Can be repeated                       |
| `--raise-on-missing-attachments`, `--no-raise-on-missing-attachments` | `send-email`        | Whether a missing file is an error                      |
| `--to TEXT`                                                           | both                | A recipient. Can be repeated                            |
| `--from TEXT`                                                         | both                | The sender address                                      |
| `--smtp-host TEXT`                                                    | both                | SMTP server as `host:port`. Can be repeated             |
| `--smtp-username TEXT`, `--smtp-password TEXT`                        | both                | SMTP login. The password is visible in the process list |
| `--use-starttls`, `--no-use-starttls`                                 | both                | Whether to use STARTTLS                                 |
| `--timeout FLOAT`                                                     | both                | Seconds to wait for the server                          |
| `--raise-on-invalid-recipient`, `--no-raise-on-invalid-recipient`     | both                | Whether an invalid recipient is an error                |

An option you leave out is taken from the configuration. `--smtp-host` replaces the servers in the
configuration (`email.smtp_hosts`) for this one call; one of the two must name a server.
Without `--to`, the recipients from the configuration are used.

The keys of the `[email]` section, with the rules for attachments, are in the
`config.d/50-mail.toml` file that `config-deploy` writes.

## Other commands

- `info` prints name, version, homepage and author of the installed package.
- `logdemo --theme NAME` prints sample log lines. The themes are `classic`, `dark`, `neon` and `pastel`.
- `hello` prints `Hello World` and exits with 0.
- `fail` raises an error on purpose and exits with 1. It shows how errors look, with and without
  `--traceback`.

## Exit codes

| Code | Meaning                                                                                                                                          |
|------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| 0    | Done. Also when `ocr --grep` found nothing                                                                                                       |
| 1    | Failed: `click-text` found no matching word, the VNC password is wrong or missing, the server sent something unexpected, or tesseract is missing |
| 2    | Wrong call, such as a missing `--port` or an unusable `--delay-scale`, or a file or folder that does not exist                                   |
| 13   | No permission to write the file                                                                                                                  |
| 22   | Invalid value, such as an unknown key name, a click outside the screen, or an email without a sender                                             |
| 69   | The email could not be sent                                                                                                                      |
| 77   | The security rules refused an email attachment                                                                                                   |
| 78   | The configuration is invalid, or names no SMTP server for an email. Each problem is one line on stderr                                           |
| 110  | The server did not answer within 15 seconds                                                                                                      |

An unreachable server and an unknown host name end with the error number of the operating system. On
Linux these are 111 (connection refused) and 254 (unknown name). Scripts should treat every code other
than 0 as a failure. The codes 13, 22 and 110 are the ones Linux uses and can differ elsewhere.
