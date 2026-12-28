"""C28 — outside a terminal, no write leaves the CLI without ``--yes``."""

from __future__ import annotations

import json

import httpx
import pytest
import typer.main as tm
from typer.testing import CliRunner

from orbiads_cli import client as client_mod
from orbiads_cli import output
from orbiads_cli.main import app
from orbiads_cli.write_policy import is_write

runner = CliRunner()

PREVIEW = {"preview": [{"operation": "delete", "irreversible": True}], "confirmationToken": "tok"}


@pytest.fixture
def sent(monkeypatch):
    """Requests received by a fake backend that accepts everything."""
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        body = json.loads(request.content) if request.content[:1] == b"{" else {}
        dry = (
            body.get("dryRun")
            or (body.get("params") or {}).get("dryRun")
            or request.url.params.get("dryRun") == "true"
        )
        return httpx.Response(200, json={"data": PREVIEW if dry else {}, "error": None})

    real = httpx.Client
    monkeypatch.setattr(
        client_mod.httpx, "Client", lambda **kw: real(**kw, transport=httpx.MockTransport(handler))
    )
    return seen


def _writes(requests):
    return [
        r for r in requests
        if is_write(r.method, r.url.path, json=json.loads(r.content or "null")
                    if r.content[:1] in (b"{", b"") else None, params=dict(r.url.params))
    ]


def _leaf_commands(group, prefix=()):
    for name, cmd in group.commands.items():
        if getattr(cmd, "commands", None):
            yield from _leaf_commands(cmd, (*prefix, name))
        else:
            yield (*prefix, name), cmd


# Values accepted by the commands that validate their options locally.
_SPECIAL = {
    ("orders", "lifecycle"): ["pause", "5"],
    ("line-items", "lifecycle"): ["pause", "--ids", "5"],
    ("creatives", "register"): ["--type", "VIDEO", "--advertiser-id", "1", "--name", "n",
                                "--vast-url", "https://x.test/v.xml"],
    ("reporting", "skill"): ["--action", "create_alert", "--params-json", "{}"],
}


def _argv(path, cmd, body):
    if path in _SPECIAL:
        return [*path, *_SPECIAL[path]]
    argv = list(path)
    for param in cmd.params:
        if not param.required:
            continue
        kind = param.type.name
        value = body if param.name in ("file", "path") or "file" in param.name else (
            "1" if kind in ("integer", "integer range", "float") else "abc")
        argv += [value] if param.param_type_name == "argument" else [param.opts[0], value]
    return argv


ALL = [
    (path, cmd)
    for path, cmd in _leaf_commands(tm.get_command(app))
    if path[0] not in ("auth", "config", "api")
]


@pytest.mark.parametrize("path,cmd", ALL, ids=[" ".join(p) for p, _ in ALL])
def test_no_command_writes_without_yes(sent, tmp_path, path, cmd):
    """Every command of the binary, including the ones added later."""
    body = tmp_path / "body.json"
    body.write_text(json.dumps({"adUnitIds": ["1"], "name": "n"}), encoding="utf-8")
    result = runner.invoke(app, _argv(path, cmd, str(body)))
    assert _writes(sent) == [], result.output
    assert not isinstance(result.exception, (AttributeError, TypeError, KeyError))


@pytest.mark.parametrize(
    "argv",
    [
        ["orders", "archive", "123"],
        ["orders", "lifecycle", "delete", "5"],
        ["inventory", "archive-ad-unit", "9"],
        ["inventory", "delete-key", "9"],
        ["inventory", "placement-archive", "9"],
        ["ad-review", "block", "a1", "--web-property", "w"],
        ["ad-review", "allow", "a1", "--web-property", "w"],
        ["reporting", "skill", "--action", "create_alert", "--params-json", "{}"],
        ["creative-wrappers", "deactivate", "3"],
        ["reporting", "gam-reports", "delete", "8"],
        ["network", "switch", "--network-code", "1"],
        ["jobs", "duplicate", "j1"],
        ["api", "request", "DELETE", "/api/gam/placements/9"],
        ["auth", "disconnect-gam"],
    ],
)
def test_refusal_then_yes(sent, argv):
    refused = runner.invoke(app, argv)
    assert refused.exit_code == output.EXIT_CONFIRMATION_REQUIRED == 7
    assert "--yes" in refused.stderr
    assert _writes(sent) == []

    assert runner.invoke(app, [*argv, "--yes"]).exit_code == 0
    assert len(_writes(sent)) == 1


def test_two_step_write_shows_the_preview_before_refusing(sent):
    result = runner.invoke(app, ["orders", "lifecycle", "delete", "5"])
    assert result.exit_code == 7
    assert "IRREVERSIBLE" in result.stderr
    assert len(sent) == 1


def test_in_a_terminal_a_command_without_its_own_question_still_asks(sent, monkeypatch):
    monkeypatch.setattr(output, "_is_interactive", lambda: True)
    asked = []
    monkeypatch.setattr(output.typer, "confirm", lambda msg, err: asked.append(msg) or False)
    assert runner.invoke(app, ["jobs", "duplicate", "j1"]).exit_code == 0
    assert sent == [] and "/api/jobs/j1/duplicate" in asked[0]

    asked.clear()
    monkeypatch.setattr(output.typer, "confirm", lambda msg, err: asked.append(msg) or True)
    runner.invoke(app, ["inventory", "archive-ad-unit", "9"])
    assert len(_writes(sent)) == 1 and len(asked) == 1  # one question, not two


def test_deal_creation_shows_its_cost(sent, tmp_path):
    body = tmp_path / "deal.json"
    body.write_text(json.dumps({"floorPriceMicros": 1}), encoding="utf-8")
    result = runner.invoke(app, ["programmatic", "deals", "create", "-f", str(body)])
    assert result.exit_code == 7 and "5 credits" in result.stderr


@pytest.mark.parametrize(
    "argv",
    [
        ["billing", "balance", "--json"],
        ["--json", "billing", "balance"],
        ["billing", "balance", "--output", "json"],
        ["billing", "balance", "--output=json"],
    ],
)
def test_global_options_are_accepted_anywhere(sent, argv, monkeypatch):
    result = runner.invoke(app, argv)
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["credits"] == 0


def test_a_dry_run_flag_ignored_by_the_server_does_not_open_the_gate():
    assert not is_write("POST", "/api/gam/orders/lifecycle", json={"dryRun": True})
    assert is_write("POST", "/api/gam/orders", json={"dryRun": True})
    assert is_write("POST", "/api/gam/reporting/skill", json={"action": "create_alert"})
    assert not is_write("POST", "/api/gam/reporting/skill", json={"action": "fetch_mcm_earnings"})


def _bodies(requests):
    return [json.loads(r.content) for r in requests]


@pytest.mark.parametrize("verb", ["allow", "block"])
def test_ad_review_sends_the_token_of_the_preview(sent, verb):
    """A direct dryRun=false without a token is refused by the server (428)."""
    argv = ["ad-review", verb, "a1", "a2", "--web-property", "w", "--yes"]
    assert runner.invoke(app, argv).exit_code == 0
    body = {"webPropertyId": "w", "adIds": ["a1", "a2"]}
    assert _bodies(sent) == [{**body, "dryRun": True}, {**body, "confirmationToken": "tok"}]


def test_reporting_skill_executes_with_the_token_of_the_preview(sent):
    argv = ["reporting", "skill", "--action", "create_alert", "--params-json", '{"metric": "m"}']
    assert runner.invoke(app, [*argv, "--yes"]).exit_code == 0
    assert [b["params"] for b in _bodies(sent)] == [
        {"metric": "m", "dryRun": True},
        {"metric": "m", "confirmationToken": "tok"},
    ]


def test_prebid_leaves_the_currency_to_the_network(sent):
    argv = ["prebid", "preview", "--ad-unit-code", "h", "--sizes", "300x250", "--creative-map",
            '{"300x250": [1]}']
    result = runner.invoke(app, argv)
    assert result.exit_code == 0, result.output
    assert runner.invoke(app, [*argv, "--currency", "USD"]).exit_code == 0
    first, second = _bodies(sent)
    assert "currency" not in first
    assert second["currency"] == "USD"


def test_the_printed_prebid_instruction_really_executes(sent):
    argv = ["prebid", "cleanup", "--ad-unit-code", "h"]
    shown = json.loads(runner.invoke(app, argv).stdout)["confirmationInstruction"]
    assert runner.invoke(app, [*argv, *shown.split("re-run with ")[1].split()]).exit_code == 0
    assert _bodies(sent)[1]["dryRun"] is False
    assert _bodies(sent)[1]["confirmationToken"] == "tok"
