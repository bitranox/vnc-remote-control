# Changelog

All notable changes to this project will be documented in this file following
the [Keep a Changelog](https://keepachangelog.com/) format.


## [Unreleased]

## [1.2.9] - 2027-01-02

### Changed

- Runtime floors raised: `lib_cli_exit_tools>=2.5.1`, `lib_layered_config>=9.2.1`,
  `python-dotenv>=1.2.5`.

### Fixed

- `ocr` and `click-text` delete the screenshot they take. It stayed in the temporary folder, so every run
  left a picture of the screen there.
- A screenshot no longer fails with "unexpected server message" when the server rings its bell or sends its
  clipboard or colour map first.
- Out-of-range values are refused before anything is sent. `--port` takes 1 to 65535. A pause from
  `--delay-scale` or the `[vnc]` section is at most 3600 seconds and never negative, infinite or NaN;
  such a value used to fail after the key-down and left the key held on the guest. A click outside the
  screen raises `ValueError` naming the screen size instead of a `struct.error` or a click that
  lands elsewhere.
- `send-email --smtp-host H` and `send-notification --smtp-host H` send through `H` when the
  configuration names no SMTP host. They exited 78 "No SMTP hosts configured" before.
- `filter_words`, `run_tesseract_tsv` and `tesseract_available` can be imported from
  `vnc_remote_control`, like the other OCR functions.
- `type` sends the X11 keysym of every printable character. Characters beyond Latin-1, such as Cyrillic,
  Greek or Polish letters, were sent as bare code points, so an X VNC server dropped them or typed another
  character. A server whose own key table lists a rare character by its bare code point, such as the capital
  sharp s or the bullet, ignores that character now.
- A tab in the text of `type` presses the Tab key. It was sent as a number no key has.
- `config-deploy --help` names `config.d/60-vnc.toml` among the files it writes.

### Documentation

- The README says first why the program exists and what it is for, and is short. The commands, options and
  exit codes are in `docs/usage.md`, the Python API in `docs/library.md`.
- openvmm is no longer called a server that knows the guest's layout: it presses the keys of a US keyboard
  unless it has a keyboard layout setting.
- `INSTALL.md` describes one way to install: uv, with uv's own Python 3.15 and a seven-day cooldown for
  new releases.
- `ai-disclosure.md` names what CI checks, what no automated test covers, and the decisions made since it
  was written.
- `DEVELOPMENT.md` and `SECURITY.md` describe CI and the release as they run now.
- The Claude Code skill installs the program with the same cooldown. It says that an OCR pattern is
  searched inside one word at a time, where `--delay-scale` and `--set` go, and what to do when the
  console freezes.

## [1.2.8] - 2026-12-13

### Fixed

- A `--set` value holding a byte that is not valid UTF-8 (on POSIX it reaches Python as a lone
  surrogate) is again kept as the text given. The previous release handed such text to
  pydantic-core, which raised `TypeError`, and the command failed. The text is encoded before
  parsing, so the byte is refused like any other value that is not JSON.
- Runtime floor raised: `lib_layered_config>=9.1.1`, which keeps an environment value holding such
  a byte as text too.

## [1.2.7] - 2026-12-13

### Changed

- `--set` values are parsed with pydantic-core (`pydantic_core.from_json`, through the existing
  `pydantic` dependency) instead of orjson, on every interpreter, free-threaded 3.14t and 3.15t
  included. orjson is no longer a dependency: it ships no free-threaded build and carries four
  unpatched advisories (PYSEC-2026-4403 to 4406). `NaN`, `Infinity`, a number that overflows a
  float and a lone surrogate escape still leave the value the string typed. An integer beyond the
  64-bit range now keeps its exact value (orjson read it as a float), and a value nested deeper
  than 200 levels now stays the string typed (orjson parsed up to 1024).

## [1.2.6] - 2026-11-21

### Added

- `vnc-remote-control key --help` lists every key name `key` accepts, generated from the keymap, so the
  list cannot fall behind it. The README, the module reference and the `vnc-remote-control` skill point
  at it instead of a partial list ending in "...".

## [1.2.5] - 2026-11-20

### Fixed

- An invalid `[vnc]` value (`--set vnc.key_up_gap=-1`, or `abc`) makes a VNC command exit 78 with one
  `Error: vnc.<key>: <reason>` line, like the other configuration sections, instead of exit 22 and
  pydantic's multi-line report.
- `[tool.uv] exclude-newer-package` exempts `vnc-remote-control` itself from the 7-day cooldown. Without it,
  `uv pip install vnc-remote-control` run inside the repository (the CI Quickstart notebook does this) picked
  a release older than the cooldown while the exempted libraries resolved to their newest release, so a
  release that adapts to a breaking library change failed its own notebook job for a week.
- Docs: `CONFIG.md` documents the `[vnc]` section (keys, defaults, how to set them); the README and
  the `vnc-remote-control` skill say only the six VNC commands need `--port`; the README names the
  libraries the RFB client uses (cryptography for VNC auth, Pillow for overlays and PNG); and
  `CONTRIBUTING.md` points at `docs/systemdesign/module_reference.md` instead of a file clones lack.
- The integration tests that send real mail skip when no recipient is configured, instead of
  failing with "No recipients configured".
- `pyproject.toml` no longer carries a `[tool.pip-audit] ignore-vulns` list: bmk audits the project's own
  `.venv`, where none of the eight listed advisories applies, so the list suppressed nothing and would only
  have hidden a future finding under one of those ids.

## [1.2.4] - 2026-11-18

### Changed

- `lib_layered_config>=8.1.0`: `DeployAction` (and `DeployResult`) are imported from the package
  root instead of the `lib_layered_config.examples` shim, which lib_layered_config 9.0.0 removes.

## [1.2.3] - 2026-11-16

### Added

- The `vnc-remote-control` skill has a "VMware Workstation VMs" section: switching on the VM's own VNC
  server in its `.vmx` file, reaching it through an SSH tunnel, and pressing space past the "Press any key to
  boot from CD or DVD" prompt of a headless Windows guest booting from an EFI ISO.

## [1.2.2] - 2026-11-12

### Fixed

- A failure while shutting down logging no longer replaces the command's result: `main()` used to
  end in a `RuntimeError` traceback ("Queue worker failed to stop within the allotted timeout") when a
  log sink such as an unreachable Graylog stalled lib_log_rich's queue, losing the exit code of a
  finished command. It now prints one warning on stderr and keeps the exit code.
- `display_config` takes its `output_format` as the plain value too (`"json"`), as an untyped caller passes it, instead of failing with `AttributeError: 'str' object has no attribute 'value'`.

### Changed

- The `lib_log_rich` floor is 8.2.0 (was 8.1.2): 8.2.0 backs off from an unreachable Graylog
  instead of stalling the log queue.

## [1.2.1] - 2026-10-30

### Docs

- The `vnc-remote-control` skill installs or upgrades in Step 0 (`uv tool install --upgrade`)
  and sends all of `qm monitor`'s output to `/dev/null` when setting a VNC password.

## [1.2.0] - 2026-10-29

### Added

- `type --us-shift` (library: `RfbClient.type_text(text, us_shift=True)`) holds Shift_L around every
  character a US keyboard types with Shift. QEMU's own VNC server, the console of a plain Proxmox
  VM, presses no Shift for a keysym, so without it `@` lands as `2` and `|` as `\`. Opt-in, because
  a layout-aware server such as openvmm needs no help.

### Changed

- The bundled skill describes the Proxmox QEMU console as it is: a unix socket to tunnel to, VNC
  password auth set with `set_password` plus `expire_password vnc never`, and `--us-shift`.

### Fixed

- `logdemo` refuses a `LOG_*` variable lib_log_rich refuses (`LOG_CONSOLE_LEVEL=bogus`) with exit 78
  and lib_log_rich's own line, as `config` does. The demo reads the variables itself, so its
  `ValueError` reached `main()` and exited with the OS errno (22 on POSIX, 87 on Windows).
- `logdemo` works with lib_log_rich 7.0, which takes a `ConsoleTheme` member rather than a string
  (it failed with `AttributeError: 'str' object has no attribute 'value'`). `--theme` offers
  lib_log_rich's own theme list, so an unknown name is a usage error (exit 2) instead of the
  library's `ValueError` reaching `main()`, whose exit code was the OS errno (22 on POSIX, 87 on
  Windows).
- The test suite no longer reads the developer's own user configuration layer. `user_layer_in_tmp_path`
  is now autouse and points the user layer (`XDG_CONFIG_HOME`, `LIB_LAYERED_CONFIG_MAC_HOME_ROOT`,
  `_APPDATA`, `_LOCALAPPDATA`) at an empty directory under `tmp_path`; `HOME` is no longer redirected,
  because git and uv read it.
- The doctests under `src/` no longer run against the machine's configuration layers: a fixture in
  `tests/conftest.py` never reaches them. The two layer redirects now live in a rootdir `conftest.py`,
  their variable lists in `tests/layer_roots.py`; pyproject sets `testpaths` to include `src` and
  `tests` (which keeps the root `conftest.py` out of doctest collection), adds `tests` to `pythonpath`
  and pyright's `extraPaths`, and gives pyright an execution environment rooted at `tests/`. A test
  checks that every doctest collected from `src/` gets both redirects.
- The test suite no longer reads the app and host configuration layers of the machine it runs on.
  An autouse fixture points lib_layered_config's three app-root variables (`LIB_LAYERED_CONFIG_ETC`,
  `_MAC_APP_ROOT`, `_PROGRAMDATA`) at an empty directory under `tmp_path`, so a system-wide deploy
  (for example a `/etc/xdg/<slug>/config.d/99-*.toml`) can no longer fail tests locally while CI stays
  green. The subprocess tests in `test_logging_dotenv_isolation.py` dropped every
  `LIB_LAYERED_CONFIG*` variable and so read the real system layers; they now keep the redirect.
- Three `config` display tests in `tests/test_cli_config.py` compare the shown SMTP hosts exactly
  (the parsed JSON value, or the whole `smtp_hosts = [...]` line) instead of searching the output for
  a host substring, which also matched `xsmtp.test.com:5870`. The substring form was what CodeQL
  flagged as `py/incomplete-url-substring-sanitization`.

## [1.1.4] - 2026-10-24

### Changed
- Raise the btx_lib_mail floor to 4.6.0.

## [1.1.3] - 2026-10-15

### Added
- Python 3.15 is a supported version: declared in the classifiers, so CI and `make test-all` run it.
- `uv.lock` is committed, and `[tool.uv] exclude-newer` sets a cooldown that keeps releases younger
  than it out of the lock. CI installs exactly the locked tree on push and pull request; the nightly
  scheduled run still resolves afresh to catch upstream breakage early.

### Changed
- The install section explains why installing with uv protects against supply-chain attacks and why
  a plain `pip install` from PyPI does not.

## [1.1.2] - 2026-10-15

### Changed
- **Synced with bitranox_template_py_cli 2.4.1** (a three-way merge from the template version
  this app last matched before the 2.0 fixes were ported by hand). The hand-ported fixes are
  replaced by the template's own versions; what only this app has stays: the `type`, `key`,
  `click`, `screenshot`, `ocr` and `click-text` commands, the RFB and OCR code behind them, the
  `[vnc]` section, the `--host`, `--port`, `--password` and `--delay-scale` options, and
  digit-only `.env` values in text settings.
- `EmailConfig` is a subclass of btx_lib_mail's `ConfMail` (`btx_lib_mail>=4.3.0`). The Python
  field names follow ConfMail (`smtphosts`, `smtp_use_starttls`, `smtp_timeout`); the keys in the
  configuration files stay the same.
- An unknown key in `[email]` or `[email.attachments]` makes `send-email` and `send-notification`
  exit 78 with `Error: Invalid configuration: email.<key>: unknown key`, one line per problem
  naming the file key. It used to be ignored.
- New `[email]` keys: `starttls_verify`, `local_hostname`, `delivery_deadline`,
  `recipient_max_count`, and `attachments.max_count`.
- A delivery error keeps the library's message; it is no longer replaced by a generic one when it
  contains a word such as "password".
- `config --profile` checks the logging configuration with `lib_log_rich.validate_config` and
  refuses what `config` without a profile refuses.
- A `--set` value appears in the `config` output with the source `cli` (was `override`).
- Console output, the VNC commands included, goes through one adapter that replaces a character
  the console codepage cannot show instead of crashing on it (a cp1252 Windows console).
- Raised the dependency floors: `lib_layered_config>=7.1.9`, `lib_log_rich>=6.5.2`,
  `btx_lib_mail>=4.3.0`.

## [1.1.1] - 2026-10-12

### Fixed
- **A digit-only `.env` value no longer stops a command with `Input should be a valid string`.**
  lib_layered_config 7.1 reads an unquoted `.env` or environment value that spells a number
  losslessly as an int, so `EMAIL__SMTP_PASSWORD=123456` or `LIB_LOG_RICH__SERVICE=4711` reached a
  text setting as a number and was refused. The `[email]` and `[lib_log_rich]` sections now turn
  such a number back into the text that was written; numeric settings still read as numbers and
  invalid values are still refused.

## [1.1.0] - 2026-10-08

### Changed
- **A refused attachment exits 77, not 1 with a traceback (exit code change).** An attachment
  btx_lib_mail's security checks refuse (a blocked extension such as `.exe`, a file under a
  blocked directory, a symlink, a file over the size limit) made `send-email` exit 1 with
  `Error: Unexpected error - Attachment security violation (...)` and log the refusal with a
  traceback, as if the program had crashed. Since btx_lib_mail 4.0.0 every blocked extension is
  refused on every platform, so this is an ordinary outcome on Linux and macOS too. It now exits
  77 (`ExitCode.ATTACHMENT_REFUSED`, sysexits `EX_NOPERM`: not permitted by policy) with one
  line, `Error: Attachment refused by security policy - <the library's reason>`, logs no
  traceback, and delivers nothing. A script that checks for 1 after a refused attachment must
  check for 77. With `email.attachments.raise_on_security_violation = false` the attachment is
  still skipped with a warning and the message sent, as before; a violation that names no attachment
  left to drop is refused in warn mode too, and now exits 77 where it exited 1.
- **Requires `btx_lib_mail>=4.0.0`.** What a user of `send-email` and `send-notification` can
  see: with no `[email.attachments] blocked_extensions` configured, the Windows dangerous
  extensions (`.exe`, `.bat`, `.ps1`, ...) are refused on Linux and macOS too, and the POSIX ones
  (`.sh`, `.py`, ...) on Windows; one send to more than 1000 recipients or with more than 100
  attachments is refused before anything is delivered (exit 22); a
  sender or recipient longer than RFC 5321 allows, and a subject with a control character or
  over 4096 characters, are refused. The shipped `50-mail.toml` names the library's default lists
  instead of listing extensions and directories the library does not use.
- **Requires lib_layered_config 7.0.1.** An unquoted `.env` value now converts like the
  environment layer, so `EMAIL__USE_STARTTLS=false` arrives as the boolean `false` rather than
  the string `"false"`.
- **Exit code change: an invalid `--profile` name exits 2.** A name such as `../x` given to the
  root's `--profile` or to `config --profile` escaped as a `ValueError` (exit 22, `info` and
  `hello` included), and given to `config-deploy --profile` failed as "Failed to deploy
  configuration" (exit 1). All three are now usage errors (exit 2). A profile FILE that does not
  load exits 78.
- **Exit code change: a configuration that does not load exits 78** for the commands that read it
  (see Fixed), where it used to exit 1 from every command.
- **The deploy port takes `set_permissions: bool | None` and `permission_overrides`.**
  `DeployConfiguration`, `deploy_configuration` and the in-memory double default
  `set_permissions` to None (the configured `enabled` decides) and forward
  `permission_overrides` to lib_layered_config's `deploy_config` unchanged. Refusals of
  `--dir-mode`/`--file-mode` use the library's wording ("unsafe directory mode 0o777: group
  write (0o020); world write (0o002)"), and a zero-padded mode such as `0000750` is accepted as
  `0o750`.
- **Requires python-dotenv** (already installed through lib_log_rich): the logging setup reads
  the `LOG_*` lines of a `.env` itself. **`InitLogging` takes `dotenv_path`**: the port is
  `init_logging(config, *, dotenv_path=None)`, and a logging double needs the keyword.
- **Exit code change: an invalid `[lib_log_rich]` value exits 78, no longer 22**, and only for the
  commands that read the configuration (see Fixed); the others now run.
- **`click` is a declared dependency.** The package imports it directly (`adapters/cli/main.py`,
  `commands/config.py`) but only had it through rich-click. A new test fails when a runtime
  import is missing from `[project].dependencies`.

### Fixed
- **`email.smtp_hosts` and `email.recipients` set to nothing mean not configured.** A bare YAML
  key or an environment `null` was refused as "Input should be a valid list" for both settings.
  Both now read `None` as an empty list.
- **`build_testing()` can run a command.** The in-memory logging initializer was a no-op while every
  command binds job context onto the lib_log_rich runtime, so any command under the testing
  composition raised `RuntimeError('lib_log_rich.init() must be called before using the logging
  API')`. It now starts a quiet runtime (no journald, event log, Graylog or queue; console at ERROR;
  no `.env` loading). Under `build_testing()` a command's `logger.error` line now reaches stderr
  ahead of its `Error:` line.
- **No more `SystemExit: N` on stderr.** The email and config commands and `click-text` (when no
  on-screen text matched) raised a bare `SystemExit`, which `main()`'s catch-all branch printed as
  `SystemExit: 78` (or `: 1`) after the real error message. They now exit through click's context
  (`ctx.exit`), and `main()` returns the exit code rich_click's `main()` hands back instead of
  discarding it. Exit codes are unchanged. `typed_click` gains a typed `get_current_context`
  wrapper for the helpers that have no `ctx` parameter.
- **A failed send is reported once.** click's `Exit` subclasses `RuntimeError`, so the send-result
  exit raised inside the delivery `try` was caught again by the `DeliveryError`/`RuntimeError`
  branch, adding "SMTP delivery failed" to the correct "sending failed". The send result is
  handled in the `try`'s `else`, and `config-deploy` re-raises an `Exit` before its catch-all.
- **A broken configuration file no longer disables every command.** The root group loaded the
  configuration before any subcommand option was parsed and let a load error escape, so a
  malformed `config.toml` made every command, `--help` and `config-deploy` (the command that
  replaces the file) exit 1 with empty stdout. The root now records the failure
  (`adapters/cli/config_load.py`); `config`, `send-email`, `send-notification` and the VNC
  commands that open a connection with the configured timings (`type`, `key`, `click`,
  `screenshot`, `click-text`) refuse with exit 78 and one line naming it (before they log an
  action such as "Typing text into guest", which they never take), while `config-deploy`,
  `config-generate-examples`, `ocr`, `info`, `hello` and help still run (`config-deploy` reads
  nothing from that configuration, see the next entry, so `config-deploy --force` replaces the
  broken file). An
  unreadable file takes the same path, and so does an `--env-file` that is not UTF-8 (the line
  names the file). `--traceback` prints the loader's chained traceback before the line. Any other
  exception from the loader is a bug and propagates as one.
- **Command-line mistakes are usage errors, checked before loading.** A malformed `--set` or an
  invalid `--profile` name is refused with exit 2 for every command, `info` and `hello` included,
  so a broken file cannot hide it. So are two `--set` values that give one key a value and put a
  key under it (`--set a.b=1 --set a.b.c=2`), which escaped as a `TypeError` (exit 22) in one order
  and silently dropped the earlier value in the other. `config --profile X` reloads with the
  root's `--env-file` instead of searching for another `.env`.
- **An invalid `[email]` section is reported one line per problem.** `send-email` and
  `send-notification` exited 78 with pydantic's multi-line report and documentation URLs. They now
  print one line per problem, `Error: Invalid configuration: email.<key>: <reason>` (an
  `[email.attachments]` setting is named by its nested key, and the refused input is never
  shown), and still exit 78. An invalid option value (`--timeout -5`) still exits 22, now in the
  same one-line form (`Error: Invalid option value: ...`). Both are logged with the problem list.
- **`[lib_layered_config.default_permissions]` now takes effect, and only the configuration
  files decide it.** The per-layer modes were read, but only `enabled` was ever used, so
  `--set lib_layered_config.default_permissions.user_directory='"0o750"'` still produced a `0o700`
  directory, and a malformed mode silently fell back to the default. `config-deploy` now hands its
  options and any `--set` of the section to lib_layered_config, which deploys each target with its
  configured directory and file mode (`--dir-mode`/`--file-mode` still win) and reads the section
  itself: from the bundled defaults, the configuration files the deploy does not overwrite and the
  environment, never from `.env` (nor `--env-file`). So a `.env` in the working directory can
  neither change a deployed mode nor block a deploy, and `config-deploy --force` replaces a
  deployed file that does not parse or holds a bad value without further options. A malformed or
  out-of-range mode, a bare integer (TOML `user_file = 400` is decimal 400, i.e. `0o620`), an
  unsafe mode, a non-boolean `enabled`, a section that is not a table or an unknown key stops the
  command with exit 78 before anything is written: one `Error:` line per problem naming the key
  and where it was set (`(source: override)` for a `--set`), then, for a configured value, a hint
  that both `--dir-mode` and `--file-mode` deploy anyway. `--no-permissions` together with
  `--dir-mode` or `--file-mode` is a usage error (exit 2). The report says "(permissions not set)"
  only for an explicit `--no-permissions`, and "Deployed configuration" is logged after the
  deploy rather than "Deploying configuration" before it.
- **A `.env` reaches logging and nothing else.** The logging setup called lib_log_rich's
  `enable_dotenv()`, which copied every line of the nearest `.env` into the process environment, so
  a later configuration load (`config --profile`, the deploy's permission read) took an
  app-prefixed `.env` line for the environment layer: a prefixed
  `..._DEFAULT_PERMISSIONS__USER_FILE=400` in the working directory refused `config-deploy` even
  under `--env-file`. Logging now copies only the `LOG_*` lines, never over a variable that is
  already set, and reads them from the `--env-file` when one is given; otherwise from the nearest
  `.env` up to the project root, without changing directory and passing over a directory it cannot
  read. A `.env` that is not UTF-8 no longer stops logging from starting. Other `.env` lines
  (`DEVELOPMENT_MODE=1` included) no longer reach the environment; set such a variable in the
  environment itself.
- **An invalid `[lib_log_rich]` value no longer disables every command.** A value lib_log_rich
  refuses (`rate_limit = "100:60"`, `queue_maxsize = 0`, an unknown `console_level`) exited 22
  with pydantic's multi-line report from every command, `config-deploy --force` and the VNC
  commands included. It is now a configuration failure like a broken file: logging starts with
  its defaults, the commands that read the configuration refuse with exit 78 and one line per
  problem (`lib_log_rich.rate_limit: Input should be a valid tuple`), and the other commands run.
  `InvalidLoggingConfigError` (a `ConfigurationError`) is what the logging setup raises for it.
- **A refused `LOG_*` variable no longer disables every command (exit code change).** A value
  lib_log_rich refuses in a `LOG_*` variable, set in the environment or in the `.env` logging
  reads (`LOG_CONSOLE_LEVEL=bogus`, also in the `--env-file`), made every command, `info`,
  `hello` and `config-deploy` included, exit 22 with `ValueError: Unknown log level: 'bogus'`.
  Logging now falls back to its defaults; when the refused setting is a `LOG_*` variable, that
  start hides every `LOG_*` variable (and puts each back afterwards), since lib_log_rich reads
  them on every start. Only the commands that read the configuration (`config`, `send-email`,
  `send-notification`, `type`, `key`, `click`, `screenshot`, `click-text`) exit 78; the others
  run with exit 0. The 78 carries lib_log_rich's own message, `Error: lib_log_rich: Unknown log
  level: 'bogus'`, which may name neither the variable nor where it was set. A refused
  `[lib_log_rich]` value leaves every valid `LOG_*` variable in force for the fallback: only a
  refused variable hides them.
- **The testing composition ignores the developer's `LOG_*` variables.** `build_testing()`'s
  logging runtime (`init_logging_in_memory`) now starts with every `LOG_*` variable hidden and
  puts them back afterwards. A `LOG_CONSOLE_LEVEL=bogus` in the shell running the tests made
  every command under `build_testing()` fail with `ValueError: Unknown log level: 'bogus'`, and a
  valid one changed the quiet test runtime. Production logging is unaffected. The helper is
  public as `adapters.logging.setup.log_variables_hidden`.
- **`config-deploy --force` with nothing to write no longer tells the user to use `--force`.**
  When every target file already held the bundled content it printed "No files were created
  (all target files already exist)" and "Use --force to overwrite existing configuration files"
  although `--force` was given. It now says "No files were written: every target file is already
  identical to the bundled one." Without `--force` the message is unchanged.
- **`[email.attachments] max_size_bytes = 0` disables the size check, as documented.** The 0 was
  read as "no limit" and then handed to btx_lib_mail as a missing setting, which the library
  fills with its default, so an attachment over 25 MiB was still refused. The lifted limit now
  reaches the library as a setting; `EmailConfig.to_conf_mail()` carries it too.
- **The documented `.env` and environment syntax for lists and tables works.**
  `defaultconfig.d/50-mail.toml` and `defaultconfig.d/90-logging.toml` showed comma-separated lists
  (`EMAIL__SMTP_HOSTS=a:587,b:587`, `EMAIL__RECIPIENTS=...`) and `LEVEL=style` / `field=regex`
  pairs, but a comma-separated value arrives as ONE string in both layers: one bogus SMTP host, or
  a logging table that is refused. They now show a JSON array or object (unquoted in `.env`,
  shell-quoted in the environment) or one key per entry (`EMAIL__SMTP_HOSTS__0=...`), and say how
  an unquoted value converts. `lib_log_rich.rate_limit` and `lib_log_rich.graylog_endpoint` were
  shown as `100:60` and `graylog.example.com:12201`, strings that are refused (exit 78); they now
  show `[100,60]` and `["graylog.example.com",12201]`.

### Security
- **`config-deploy` refuses unsafe and malformed modes.** `--dir-mode -1` passed the unbounded
  octal parser as `-1`, and `--dir-mode 777`, a setuid bit or a group-writable mode was handed on
  for a directory that can hold the SMTP password. `--dir-mode`/`--file-mode`
  are now parsed by lib_layered_config's `DeployMode`, the rule the library applies to configured
  modes too: a plain octal literal within `0`..`0o7777`, no setuid, setgid or sticky bit, no group
  or world write, no execute bit on a file, and the owner keeps `rwx` on a directory and `rw` on a
  file. A refusal is a usage error (exit 2) naming the bits, and nothing is written.
- **An attachment allow or block list in the wrong form is refused, not dropped.** The
  `[email.attachments]` lists `allowed_extensions`, `blocked_extensions`, `allowed_directories`
  and `blocked_directories` read any value that was not a list as "not configured", so a
  comma-separated environment value (`.pdf,.txt`, which arrives as one string; only a JSON array
  `[".pdf", ".txt"]` arrives as a list) silently replaced the configured list with btx_lib_mail's
  defaults: a configured whitelist was lifted, a configured blacklist replaced. Such a value, and
  a number, boolean or table, is now refused: `send-email` and `send-notification` exit 78 with
  `Error: Invalid configuration: email.attachments.<key>: expected a list ...`. An empty value
  (`[]`, an empty or whitespace-only string) still means "not configured". From Python, a tuple
  is read like a list and a set like a frozenset (an empty one still disables the list).
  `smtp_hosts` and `recipients` no longer empty a tuple or a non-list value: a tuple is read as a
  list, a number is refused.

### Removed
- `adapters/config/permissions.py` (`PermissionDefaults`, `get_permission_defaults`,
  `get_modes_for_target`, `parse_mode`): lib_layered_config reads and checks the permission
  settings itself.

## [1.0.4] - 2026-07-30

### Changed

- **The shipped skill's plugin version now tracks the package version.** bmk 3.14.0 raises
  `.claude-plugin/plugin.json` to the package version on bump, push and release, and never lowers
  it. An install re-fetches a skill only when that version changes, so the two numbers drifting
  apart meant a skill edit could ship to nobody. No functional change.

## [1.0.3] - 2026-07-30

### Changed

- **Version line raised past the shipped skill's.** The Claude Code plugin in
  `.claude-plugin/plugin.json` was at 1.0.2 while the package was at 0.2.3, because the skill
  ships more often than the package it documents. bmk now slaves the plugin version to the
  package version, and that sync must never move an install backward, so the package version
  is raised past it once here. No functional change; the crossing of 1.0 is a consequence of
  that alignment, not a stability claim made on its own.

## [0.2.3] - 2026-07-24

### Fixed
- Latest ruff now enforces `PLR0917` (too many positional arguments): CLI command
  callbacks and the internal `_execute_deploy` helper take their options
  keyword-only, matching how Click already invokes them.
- A doctest in `permissions.get_modes_for_target` broke after `TC003` moved
  `DeployTarget` behind `TYPE_CHECKING`; the doctest now imports it directly so it
  stays runnable outside type-checking.

### Changed
- Removed the blanket `[tool.ruff.lint].ignore` list (`RUF002`, `RUF022`,
  `PLC0415`, `TC001`, `TC002`, `TC003`, `TC006`) and fixed every violation at the
  root instead: sorted `__all__` (`RUF022`), moved type-only imports under
  `TYPE_CHECKING` or quoted `cast()` expressions (`TC001`/`TC002`/`TC003`/`TC006`),
  and replaced ambiguous en-dashes in docstrings with ASCII hyphens (`RUF002`).
- Added `[tool.ruff.lint.flake8-type-checking].runtime-evaluated-base-classes`
  for `pydantic.BaseModel` so Pydantic field-type imports stay available at
  runtime instead of being pushed into `TYPE_CHECKING`.
- `PLC0415` (deferred imports): moved trivial deferred imports in
  `adapters/cli/commands/logging.py` and `adapters/cli/main.py` to module top;
  kept the genuine circular-import break in `adapters/cli/root.py` and the
  intentional lazy load of in-memory test adapters in
  `composition/__init__.py`, both now annotated with `# noqa: PLC0415` and a
  reason. Test-only deferred imports are now covered by a `tests/*.py`
  per-file-ignore instead of being fixed one by one.

## [0.2.2] - 2026-06-22

### Documentation
- Driving-with-an-LLM skill: documents authentication (VNC has no username, only a
  password, passed via `--password` or the `VNC_REMOTE_CONTROL_PASSWORD` environment
  variable) and adds connection (`--host`/`--port`) and `--delay-scale` examples.

## [0.2.1] - 2026-06-22

### Changed
- Release/CI workflows synced from the `default_cicd_public` template: PyPI publish
  now uses hybrid auth (API token, or OIDC Trusted Publisher when no token secret is
  set), and CI adds an import-linter architecture gate.

### Documentation
- README: clarified that the tool is a pure client, installed only on the control or
  development box, with nothing on the targets.
- Driving-with-an-LLM skill: documents the `--password` and `--delay-scale` global
  options, adds a `click-text` fallback for low-contrast or placeholder text, and
  generalizes the server-side keyboard-layout wording (openvmm as an example, not a
  requirement).

## [0.2.0] - 2026-06-22

### Added
- Tunable key/click timing for sluggish or legacy guests. A global `--delay-scale`
  option multiplies every event delay, and a `[vnc]` configuration section sets the
  individual delays (`key_down_hold`, `key_up_gap`, `click_move_gap`, `click_hold`,
  `click_release_gap`) via config files, environment variables, or `--set`.
- `RfbTimings` value object in the public API; `RfbClient` now accepts a `timings`
  parameter.
- README "When this is useful" documents driving legacy desktop software that has
  only a GUI (no API, CLI, or accessibility tree).

### Fixed
- Corrected stale template leftovers and non-ASCII characters in CONFIG.md.

## [0.1.0] - 2026-06-22

### Added
- Initial release. A VNC/RFB remote-control CLI with the subcommands `type`,
  `key`, `click`, `screenshot`, `ocr`, and `click-text`, built on the bitranox
  CLI-application skeleton (clean architecture, rich-click, `lib_cli_exit_tools`).
- Literal-keysym typing: `type` sends each character's keysym (its code point),
  the way a standard VNC client does. The guest keyboard layout is a server-side
  setting (a layout-aware server such as openvmm maps the keysyms), so the client
  does no layout compensation.
- Coordinate model with no scaling: screenshot pixels equal click coordinates,
  with `--mark X,Y` and `--grid N` overlays to confirm a coordinate.
- OCR-based commands (`ocr`, `click-text`) that report and click on-screen text.
- Authentication: None and VNC-password (DES challenge) security types. Pass a
  password with `--password` or the `VNC_REMOTE_CONTROL_PASSWORD` environment
  variable.
- Screenshots are written as PNG with Pillow.

### Requirements
- Runtime dependencies: rich-click, lib_cli_exit_tools, lib_log_rich,
  lib_layered_config, btx_lib_mail, pydantic, orjson, pillow, cryptography.
- tesseract is a required system dependency for the OCR commands `ocr` and
  `click-text`. Install `tesseract-ocr` (Debian/Ubuntu), `tesseract` (macOS via
  brew, Windows via choco). `type`, `key`, `click`, and `screenshot` do not need
  it.
