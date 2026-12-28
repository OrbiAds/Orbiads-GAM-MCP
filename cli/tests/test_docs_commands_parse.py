"""C28 — every ``orbiads …`` command published in ``orbiads/`` is accepted by the real parser."""

from __future__ import annotations

import inspect
import re
import shlex
from pathlib import Path

import click
import pytest
import typer.main as tm

from orbiads_cli.main import app

ORBIADS = Path(__file__).resolve().parents[2]
FILES = [
    f
    for pattern in ("*.md", "*.yml", "*.yaml", "*.sh")
    for f in sorted(ORBIADS.rglob(pattern))
    if f.name != "CHANGELOG.md" and "node_modules" not in f.parts and ".venv" not in f.parts
]
_COMMAND = re.compile(r"(?:^[\s$>-]*|`|\$\()(orbiads (?:-|[a-z])[^`|#<>)\n;&]*)")
# <id>, "$CAMPAIGN_ID", {name}: replaced before the search, which stops at ">".
_PLACEHOLDER = re.compile(r"<[^<>]*>|\$\{?\w+\}?|\{[a-z_]+\}")
# Table cells and sentences that name a group, not a command to run.
_NOT_A_COMMAND = {"orbiads mcp", "orbiads skill", "orbiads orchestrator"}


def _examples():
    for path in FILES:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = _PLACEHOLDER.sub("1", line)
            for match in _COMMAND.finditer(line):
                command = match[1].strip().rstrip(".,:\\").strip()
                if " ".join(command.split()[:2]) in _NOT_A_COMMAND:
                    continue
                yield pytest.param(
                    command, id=f"{path.relative_to(ORBIADS)}:{number}:{command[:60]}"
                )


def _refusal(command: str) -> str | None:
    words = [w for w in shlex.split(command)[1:] if w not in ("...", "…")]
    root = tm.get_command(app)
    ctx = None
    cmd: click.Command = root
    args = words
    name = "orbiads"
    try:
        while True:
            # A command kept only to say "use the MCP server" is not an example to publish.
            if (inspect.getdoc(cmd.callback) or "").startswith("Not available"):
                return "MCP-only command"
            ctx = cmd.make_context(name, list(args), parent=ctx)
            if not isinstance(cmd, click.Group):
                return None
            rest = [*ctx.protected_args, *ctx.args] if hasattr(ctx, "protected_args") else ctx.args
            if not rest:
                return None
            name, sub, args = cmd.resolve_command(ctx, rest)
            cmd = sub
    except click.exceptions.Exit:
        return None  # --help, --version, or a group shown alone
    except click.MissingParameter:
        # Docs may shorten the command; an unknown name or option may not.
        return None
    except click.ClickException as exc:
        return f"{type(exc).__name__}: {exc.format_message()}"


@pytest.mark.parametrize("command", _examples())
def test_the_published_command_is_accepted(command):
    assert _refusal(command) is None


def test_the_scan_is_not_vacuous():
    assert len(list(_examples())) > 100
    assert _refusal("orbiads config set token x")
    assert _refusal("orbiads nothing here")
    assert _refusal("orbiads campaigns pause 1") == "MCP-only command"
    assert _refusal("orbiads campaigns list --json") is None
