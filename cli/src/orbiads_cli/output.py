"""Output formatters and global helpers for OrbiAds CLI.

All data output goes to stdout (table / JSON / CSV).
All messages (info, error, success, confirm) go to stderr.
"""

import csv
import json
import sys
from dataclasses import dataclass

import typer
from rich.console import Console
from rich.markup import escape
from rich.table import Table

_stderr = Console(stderr=True)

# Exit code of a write that was refused because nobody could confirm it.
EXIT_CONFIRMATION_REQUIRED = 7


@dataclass
class OutputContext:
    """Carries resolved output format and --yes flag through the CLI context."""

    format: str = "table"  # table | json | csv
    yes: bool = False

    @classmethod
    def from_flags(
        cls,
        json_flag: bool,
        output: str | None,
        yes: bool,
    ) -> "OutputContext":
        """Build from CLI flags with auto-detect for non-TTY."""
        fmt = "json" if json_flag else (output or "table")
        # Non-TTY auto-detect: default to JSON when piped
        if fmt == "table" and not sys.stdout.isatty():
            fmt = "json"
        return cls(format=fmt, yes=yes)


# ---------------------------------------------------------------------------
# List output
# ---------------------------------------------------------------------------


def render(data: list[dict], columns: list[str], ctx: OutputContext) -> None:
    """Render a list of dicts to stdout in the requested format."""
    if ctx.format == "json":
        print(json.dumps(data, indent=2, default=str))
    elif ctx.format == "csv":
        writer = csv.DictWriter(sys.stdout, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in data:
            writer.writerow({c: row.get(c, "") for c in columns})
    else:
        console = Console()
        table = Table()
        for col in columns:
            table.add_column(escape(col))
        for row in data:
            table.add_row(*[escape(str(row.get(c, ""))) for c in columns])
        console.print(table)


# ---------------------------------------------------------------------------
# Detail (single-object) output
# ---------------------------------------------------------------------------


def render_detail(data: dict | list | str | None, ctx: OutputContext) -> None:
    """Render a single dict to stdout (JSON or key-value pairs).

    Some routes answer with a list (rows, or bare enum names) or no data at all.
    """
    if ctx.format == "json":
        print(json.dumps(data, indent=2, default=str))
    elif isinstance(data, list) and data and all(isinstance(item, dict) for item in data):
        render(data, list(dict.fromkeys(key for item in data for key in item)), ctx)
    elif isinstance(data, list):
        for item in data:
            print(item)
    elif not isinstance(data, dict):
        if data is not None:
            print(data)
    elif ctx.format == "csv":
        # CSV for a single object: one header row + one data row
        columns = list(data.keys())
        writer = csv.DictWriter(sys.stdout, fieldnames=columns)
        writer.writeheader()
        writer.writerow(data)
    else:
        console = Console()
        for key, val in data.items():
            console.print(f"[bold]{escape(str(key))}:[/bold] {escape(str(val))}")


# ---------------------------------------------------------------------------
# Stderr helpers
# ---------------------------------------------------------------------------


def info(msg: str) -> None:
    """Print an informational message to stderr."""
    _stderr.print(escape(msg))


def error(msg: str) -> None:
    """Print an error message to stderr (red)."""
    _stderr.print(f"[red]{escape(msg)}[/red]")


def success(msg: str) -> None:
    """Print a success message to stderr (green)."""
    _stderr.print(f"[green]{escape(msg)}[/green]")


# ---------------------------------------------------------------------------
# Write confirmation
# ---------------------------------------------------------------------------


@dataclass
class _Session:
    """State of the running command, set by the root callback (``begin_command``)."""

    ctx: OutputContext | None = None
    approved: bool = False


_session = _Session()


def begin_command(ctx: OutputContext | None) -> None:
    """Start a command: no write is approved yet."""
    _session.ctx = ctx
    _session.approved = False


def _is_interactive() -> bool:
    """True when a person can read the question and answer it."""
    return sys.stdin.isatty() and sys.stderr.isatty()


def confirm(msg: str, ctx: OutputContext) -> bool:
    """Ask for confirmation of a write on stderr.

    ``--yes`` accepts. Without it, and without a terminal (agent, script, CI), the write is
    refused with exit code 7: nobody saw the question.
    """
    if ctx.yes:
        _session.approved = True
        return True
    if not _is_interactive():
        typer.echo(
            f"Confirmation required: {msg}\n"
            "Nothing was executed. There is no terminal to confirm in: check the request, "
            "then run the same command again with --yes.",
            err=True,
        )
        raise typer.Exit(code=EXIT_CONFIRMATION_REQUIRED)
    _session.approved = typer.confirm(msg, err=True)
    return _session.approved


def require_write_approval(request: str) -> None:
    """Last gate before a write leaves the CLI.

    A command that already asked its own question passes. Any other one gets a generic
    question here, so that no write can be sent without ``--yes`` or a human answer.
    """
    if _session.ctx is None or _session.approved:
        return
    if not confirm(f"This command writes to your account ({request}). Continue?", _session.ctx):
        raise typer.Exit(code=0)
