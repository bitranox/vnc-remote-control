"""Root CLI command group and global option handling.

Defines the top-level Click command group that serves as the entry point for
all subcommands. Handles global flags like --traceback, --profile, and --set.

Contents:
    * :func:`cli` - Root command group with global options.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import rich_click as click

from vnc_remote_control import __init__conf__

from . import safe_console
from .config_load import load_config, start_logging
from .constants import CLICK_CONTEXT_SETTINGS
from .context import apply_traceback_preferences, store_cli_context
from .typed_click import option, version_option

if TYPE_CHECKING:
    from collections.abc import Callable

    from vnc_remote_control.composition import AppServices


@click.group(
    help=__init__conf__.title,
    context_settings=CLICK_CONTEXT_SETTINGS,
    invoke_without_command=True,
)
@version_option(
    version=__init__conf__.version,
    prog_name=__init__conf__.shell_command,
    message=f"{__init__conf__.shell_command} version {__init__conf__.version}",
)
@option(
    "--traceback/--no-traceback",
    is_flag=True,
    default=False,
    help="Show full Python traceback on errors",
)
@option(
    "--profile",
    type=str,
    default=None,
    help="Load configuration from a named profile (e.g., 'production', 'test')",
)
@option(
    "--set",
    "set_overrides",
    multiple=True,
    default=(),
    metavar="SECTION.KEY=VALUE",
    help="Override a configuration setting (repeatable).",
)
@option(
    "--env-file",
    "env_file",
    type=click.Path(exists=True, file_okay=True, dir_okay=False, readable=True),
    default=None,
    help="Explicit .env file path (skips upward directory search).",
)
@option(
    "--host",
    default="127.0.0.1",
    show_default=True,
    help="RFB server host for the VNC subcommands.",
)
@option(
    "--port",
    type=click.IntRange(1, 65535),
    default=None,
    help="RFB server TCP port for the VNC subcommands (required by them).",
)
@option(
    "--password",
    default=None,
    envvar="VNC_REMOTE_CONTROL_PASSWORD",
    help="VNC password for servers requiring VNC auth (prefer the "
    "VNC_REMOTE_CONTROL_PASSWORD env var; a CLI value is visible in the process list).",
)
@option(
    "--delay-scale",
    type=float,
    default=1.0,
    show_default=True,
    help="Multiply every key/click delay by this factor; raise it for a sluggish guest, 0 sends without pauses.",
)
@click.pass_context
def cli(
    ctx: click.Context,
    *,
    traceback: bool,
    profile: str | None,
    set_overrides: tuple[str, ...],
    env_file: str | None,
    host: str,
    port: int | None,
    password: str | None,
    delay_scale: float,
) -> None:
    """Root command storing global flags and syncing shared traceback state.

    Loads configuration once with the profile, applies any ``--set`` overrides,
    and stores it in the Click context for all subcommands to access. A load
    failure is stored rather than raised, so a command that does not read the
    configuration still runs. Mirrors
    the traceback flag into ``lib_cli_exit_tools.config`` so downstream helpers
    observe the preference.

    Example:
        >>> from click.testing import CliRunner
        >>> runner = CliRunner()
        >>> result = runner.invoke(cli, ["hello"])
        >>> result.exit_code
        0
        >>> "Hello World" in result.output
        True
    """
    # ctx.obj is always the services factory (production or test). click types it as Any, which
    # callable() would narrow to a callable returning object; declared first, it keeps its type.
    factory: Callable[[], AppServices] | None = ctx.obj
    if not callable(factory):
        raise RuntimeError("Services factory not provided. This is a bug.")
    services = factory()
    # A load failure is recorded, not reported here: see config_load for who reports it.
    config, config_error = load_config(services, profile=profile, env_file=env_file, set_overrides=set_overrides)
    config, config_error = start_logging(services, config, config_error, env_file=env_file)
    store_cli_context(
        ctx,
        traceback=traceback,
        config=config,
        services=services,
        profile=profile,
        set_overrides=set_overrides,
        env_file=env_file,
        config_error=config_error,
        host=host,
        port=port,
        password=password,
        delay_scale=delay_scale,
    )
    apply_traceback_preferences(traceback)

    if ctx.invoked_subcommand is None:
        safe_console.echo(ctx.get_help())


# Deferred import required to break a circular dependency: this module defines
# the ``cli`` group, commands register themselves onto it, and those command
# modules import from package ancestors. This is the standard Click pattern.
def _register_commands() -> None:
    from .commands import (  # noqa: PLC0415 - circular-import break, see comment above
        cli_click,
        cli_click_text,
        cli_config,
        cli_config_deploy,
        cli_config_generate_examples,
        cli_fail,
        cli_hello,
        cli_info,
        cli_key,
        cli_logdemo,
        cli_ocr,
        cli_screenshot,
        cli_send_email,
        cli_send_notification,
        cli_type,
    )

    for cmd in (
        cli_info,
        cli_hello,
        cli_fail,
        cli_config,
        cli_config_deploy,
        cli_config_generate_examples,
        cli_logdemo,
        cli_send_email,
        cli_send_notification,
        cli_type,
        cli_key,
        cli_click,
        cli_screenshot,
        cli_ocr,
        cli_click_text,
    ):
        cli.add_command(cmd)


_register_commands()


__all__ = ["cli"]
