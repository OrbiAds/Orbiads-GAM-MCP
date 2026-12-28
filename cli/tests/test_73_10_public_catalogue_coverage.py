"""Story 73.10 — public CLI catalogue coverage guard.

Asserts that every command exposed by the OrbiAds CLI binary is documented in
`frontend/src/lib/data/cli-commands.ts` (the source for `/docs/cli/commands`).

Failure mode this guards against:
- A new `@app.command(...)` is added without a matching catalogue entry, so the
  public docs page silently under-reports the binary surface.
- A renamed command leaves a stale catalogue entry that promises a CLI verb
  the binary no longer exposes.

Both are doc-drift bugs; the binary remains the source of truth. This test
forces a manual catalogue refresh per Story 73.10 acceptance criteria AC-3.
"""

from __future__ import annotations

import re
import shlex
from pathlib import Path

import typer.main as tm

from orbiads_cli.main import app

CATALOGUE_PATH = (
    Path(__file__).resolve().parents[3]
    / "frontend"
    / "src"
    / "lib"
    / "data"
    / "cli-commands.ts"
)


def _walk_click(group, prefix: str = "") -> list[str]:
    cmds: list[str] = []
    for name, sub in group.commands.items():
        full = f"{prefix} {name}".strip()
        if hasattr(sub, "commands") and sub.commands:
            cmds.extend(_walk_click(sub, full))
        else:
            cmds.append(full)
    return cmds


def _binary_commands() -> set[str]:
    cli = tm.get_command(app)
    return set(_walk_click(cli))


def _catalogue_commands() -> set[str]:
    content = CATALOGUE_PATH.read_text(encoding="utf-8")
    return set(re.findall(r'command:\s*"orbiads\s+([^"]+)"', content))


def test_every_cli_command_is_documented() -> None:
    binary = _binary_commands()
    catalogue = _catalogue_commands()
    missing = binary - catalogue
    assert not missing, (
        f"{len(missing)} CLI command(s) missing from public catalogue "
        f"(frontend/src/lib/data/cli-commands.ts):\n  "
        + "\n  ".join(sorted(missing))
        + "\n\nAdd a CliCommand entry per missing command (see Story 73.10 spec)."
    )


def test_no_stale_catalogue_entries() -> None:
    binary = _binary_commands()
    catalogue = _catalogue_commands()
    stale = catalogue - binary
    assert not stale, (
        f"{len(stale)} stale catalogue entry(ies) reference commands the CLI no "
        f"longer exposes:\n  "
        + "\n  ".join(sorted(stale))
        + "\n\nRemove or rename in frontend/src/lib/data/cli-commands.ts."
    )


def test_catalogue_declares_required_categories() -> None:
    """Confirms cliCategories has the Epic 73 additions (features, programmatic, api)."""
    content = CATALOGUE_PATH.read_text(encoding="utf-8")
    categories_block_match = re.search(
        r"export const cliCategories[^=]*=\s*\{([^}]+)\}", content, re.DOTALL
    )
    assert categories_block_match, "cliCategories export not found in catalogue"
    block = categories_block_match.group(1)
    for required in ("features:", "programmatic:", "api:"):
        assert required in block, f"cliCategories missing key {required!r}"


# ── Flags, defaults, examples and prices (audit 2026-12: L06-1#5/#6/#7/#8, L06-3#8) ──

FEATURE_DOCS_PATH = CATALOGUE_PATH.with_name("features-docs-data.ts")


def _leaf_commands(group=None, prefix: str = "") -> dict:
    group = group or tm.get_command(app)
    leaves: dict = {}
    for name, sub in group.commands.items():
        full = f"{prefix} {name}".strip()
        if getattr(sub, "commands", None):
            leaves.update(_leaf_commands(sub, full))
        else:
            leaves[full] = sub
    return leaves


def _catalogue_entries() -> dict[str, str]:
    content = CATALOGUE_PATH.read_text(encoding="utf-8")
    blocks = re.findall(
        r'^\t"?[^":\n]+"?: \{\n((?:\t\tstatus: "\w+",\n)?)\t\tcommand: "orbiads ([^"]+)",\n(.*?)^\t\},$',
        content,
        re.DOTALL | re.MULTILINE,
    )
    blocks = [(name, status + body) for status, name, body in blocks]
    assert len(blocks) == len(_catalogue_commands())
    return dict(blocks)


def _parse(group, command_line: str) -> None:
    """Parse a documented command with the real CLI, without running it."""
    args = shlex.split(re.split(r"\s[|>]\s", command_line)[0])
    assert args[0] == "orbiads", command_line
    ctx = group.make_context("orbiads", args[1:])
    while hasattr(group, "commands"):
        name, command, rest = group.resolve_command(
            ctx, [*ctx._protected_args, *ctx.args]
        )
        ctx, group = command.make_context(name, rest, parent=ctx), command


def test_documented_flags_match_the_cli() -> None:
    commands = _leaf_commands()
    problems = []
    for name, block in _catalogue_entries().items():
        options = {
            opt: param
            for param in commands[name].params
            if param.param_type_name == "option"
            for opt in (*param.opts, *param.secondary_opts)
        }
        flags = block[block.index("flags:") : block.index("examples:")]
        documented = re.findall(r'name: "([^"]+)"((?:(?!name:).)*)', flags, re.DOTALL)
        names = {
            opt for flag, _ in documented for opt in re.findall(r"--?[\w-]+", flag)
        }
        for flag, rest in documented:
            opts = re.findall(r"--?[\w-]+", flag)
            if unknown := [opt for opt in opts if opt not in options]:
                problems.append(f"{name}: unknown {unknown}")
                continue
            default = re.search(r'default: "([^"]*)"', rest)
            real = options[opts[0]].default
            if default and default[1].lower() != str(real).lower():
                problems.append(
                    f"{name} {flag}: default {default[1]!r}, CLI has {real!r}"
                )
        problems += [
            f"{name}: required {param.opts[0]} is not documented"
            for param in options.values()
            if param.required and not names & set(param.opts)
        ]
    assert not problems, "\n".join(problems)


def test_documented_examples_are_accepted_by_the_cli() -> None:
    examples = []
    for block in _catalogue_entries().values():
        if 'status: "disabled"' not in block:
            examples += [
                a or b
                for a, b in re.findall(
                    r"cmd: (?:\"((?:[^\"\\]|\\.)*)\"|'((?:[^'\\]|\\.)*)')", block
                )
            ]
    examples = [re.sub(r"\\(.)", r"\1", e) for e in examples]
    # Multi-line commands of /docs/features/* (template literals: `\\` + newline).
    docs = FEATURE_DOCS_PATH.read_text(encoding="utf-8")
    examples += [
        code.replace("\\\\\n", " ")
        for code in re.findall(r"code: `(orbiads [^`]+)`", docs)
    ]
    assert len(examples) > 300
    cli = tm.get_command(app)
    refused = []
    for example in examples:
        try:
            _parse(cli, example)
        except Exception as exc:  # click raises several usage errors
            refused.append(f"{example}: {exc}")
    assert not refused, "\n".join(refused)


def test_command_without_a_route_is_marked_disabled() -> None:
    assert 'status: "disabled"' in _catalogue_entries()["line-items update-targeting"]


def test_creative_prices_and_free_reads() -> None:
    entries = _catalogue_entries()
    prices = {
        name: re.search(r"credits: ([\d.]+)", block)[1]
        for name, block in entries.items()
    }
    for name in ("creatives upload", "creatives upload-url", "creatives register"):
        assert prices[name] == "0.5", name
    for name in ("advertisers find", "creatives get"):
        assert prices[name] == "0", name


def test_catalogue_is_plain_utf8() -> None:
    """No double-encoded text such as "â€”" for a dash."""
    assert not re.search("â€|â”|âœ|Â§|Ã©", CATALOGUE_PATH.read_text(encoding="utf-8"))
