"""C28 — errors, exports and network failures seen through the real client.

The HTTP layer is ``httpx.MockTransport``: the envelope parsing is the code under test, so
the client itself is never mocked here.
"""

from __future__ import annotations

import json
import os
import stat
import sys

import httpx
import pytest
from typer.testing import CliRunner

from orbiads_cli import client as client_mod
from orbiads_cli import config as config_mod
from orbiads_cli.main import app
from orbiads_cli.output import OutputContext, info, render, render_detail

runner = CliRunner()


@pytest.fixture
def server(monkeypatch):
    """``server(handler)`` plugs a fake backend; returns the list of received requests."""
    real = httpx.Client

    def plug(handler):
        seen: list[httpx.Request] = []

        def record(request: httpx.Request) -> httpx.Response:
            seen.append(request)
            return handler(request)

        monkeypatch.setattr(
            client_mod.httpx,
            "Client",
            lambda **kw: real(**kw, transport=httpx.MockTransport(record)),
        )
        return seen

    return plug


def _json_file(tmp_path, data) -> str:
    path = tmp_path / "body.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


# ── envelope ────────────────────────────────────────────────────────────────


def test_an_error_sent_with_http_200_is_an_error(server, tmp_path):
    server(
        lambda r: httpx.Response(
            200,
            json={"data": None, "error": {"code": "VALIDATION_FAILED", "message": "bad blueprint"}},
        )
    )
    result = runner.invoke(
        app, ["inventory", "blueprint-push", "-f", _json_file(tmp_path, {}), "--yes"]
    )
    assert result.exit_code == 1
    assert "bad blueprint" in result.stderr
    assert "null" not in result.stdout


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(200, text="<html>proxy page</html>"),
        httpx.Response(200, json=["not", "an", "envelope"]),
        httpx.Response(500, json="boom"),
        httpx.Response(400, json={"error": "plain text"}),
        httpx.Response(200, json={"data": None, "error": "plain text"}),
    ],
)
def test_unexpected_bodies_never_look_like_a_success(server, response):
    server(lambda r: response)
    result = runner.invoke(app, ["billing", "balance"])
    assert result.exit_code == 1
    assert result.stderr.startswith("Error: ")


# ── CSV and exports ─────────────────────────────────────────────────────────

_CSV = httpx.Response(
    200, text="DATE,IMPRESSIONS\n2026-01-01,5\n", headers={"content-type": "text/csv; charset=utf-8"}
)


@pytest.mark.parametrize(
    "argv", [["reporting", "export-csv", "E1"], ["reporting", "billing-report"]]
)
def test_csv_bodies_reach_stdout(server, tmp_path, argv):
    server(lambda r: _CSV)
    result = runner.invoke(app, [*argv, "-f", _json_file(tmp_path, {})])
    assert result.exit_code == 0, result.output
    assert result.stdout == "DATE,IMPRESSIONS\n2026-01-01,5\n"


@pytest.mark.parametrize("fmt", ["csv", "json"])
def test_export_fails_when_the_server_returns_no_rows(server, fmt):
    """The route only answers ``{operationName}`` (services/gam_rest_service.py)."""
    server(lambda r: httpx.Response(200, json={"data": {"operationName": "op/7"}, "error": None}))
    result = runner.invoke(app, ["reporting", "export", "--report-id", "9", "--format", fmt])
    assert result.exit_code == 1
    assert "op/7" in result.stderr and "nothing was exported" in result.stderr
    assert result.stdout == ""


# ── network failures ────────────────────────────────────────────────────────


def _raise(exc_type):
    def handler(request):
        raise exc_type("boom", request=request)

    return handler


def test_a_write_without_answer_says_the_outcome_is_unknown(server):
    server(_raise(httpx.ReadTimeout))
    result = runner.invoke(
        app, ["orders", "create", "--name", "Q1", "--advertiser-id", "4", "--yes"]
    )
    assert result.exit_code == 1
    assert "UNKNOWN" in result.stderr and "Check" in result.stderr


@pytest.mark.parametrize("exc", [httpx.ReadTimeout, httpx.ConnectError])
def test_reads_and_unreachable_servers_never_dump_a_traceback(server, exc):
    server(_raise(exc))
    result = runner.invoke(app, ["billing", "balance"])
    assert result.exit_code == 1
    assert result.stderr.startswith("Error: ")
    assert "UNKNOWN" not in result.stderr


def test_the_client_waits_as_long_as_the_backend_works():
    client = client_mod.OrbiAdsClient({"apiUrl": "https://x.test", "token": "t"})
    assert client._http.timeout.read >= 300


# ── table output ────────────────────────────────────────────────────────────


def test_table_output_keeps_brackets_and_accepts_any_shape(capsys):
    ctx = OutputContext(format="table")
    render([{"name": "Camp [promo] x"}, {"name": "a [/x] b"}], ["name"], ctx)
    render_detail({"name": "Camp [promo] y [/x]"}, ctx)
    render_detail(["IMPRESSIONS", "CLICKS"], ctx)
    render_detail([{"id": 1, "label": "[z]"}], ctx)
    render_detail(None, ctx)
    info("template [t1] deleted")
    out, err = capsys.readouterr()
    for text in ("Camp [promo] x", "a [/x] b", "Camp [promo] y [/x]", "CLICKS", "[z]"):
        assert text in out
    assert "template [t1] deleted" in err


# ── local configuration ─────────────────────────────────────────────────────


def test_api_url_variable_wins_over_the_saved_value(server, monkeypatch):
    seen = server(lambda r: httpx.Response(200, json={"data": {}, "error": None}))
    monkeypatch.setenv("ORBIADS_API_URL", "https://staging.example.com")
    runner.invoke(app, ["billing", "balance"])
    assert seen[0].url.host == "staging.example.com"
    assert config_mod.load()["apiUrl"] == "https://test.example.com"  # not persisted


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX permissions")
def test_saving_the_token_restores_the_permissions():
    config_mod.CONFIG_FILE.chmod(0o644)
    config_mod.CONFIG_DIR.chmod(0o755)
    config_mod.set_token("new", "refresh")
    assert stat.S_IMODE(config_mod.CONFIG_FILE.stat().st_mode) == 0o600
    assert stat.S_IMODE(config_mod.CONFIG_DIR.stat().st_mode) == 0o700


def test_an_interrupted_save_keeps_the_session(monkeypatch):
    before = config_mod.CONFIG_FILE.read_text()

    def fail(*_a, **_k):
        raise KeyboardInterrupt

    monkeypatch.setattr(config_mod.json, "dump", fail)
    with pytest.raises(KeyboardInterrupt):
        config_mod.set_token("new", "refresh")
    assert config_mod.CONFIG_FILE.read_text() == before
    assert os.listdir(config_mod.CONFIG_DIR) == ["config.json"]


def test_config_set_no_longer_pretends_to_switch_the_network():
    assert runner.invoke(app, ["config", "set", "--network-code", "1"]).exit_code == 2


# ── small ones ──────────────────────────────────────────────────────────────


def test_billing_balance_does_not_call_the_cycle_start_a_renewal(server):
    server(
        lambda r: httpx.Response(
            200, json={"data": {"balance": 5, "cycleStart": "2026-01-01"}, "error": None}
        )
    )
    data = json.loads(runner.invoke(app, ["billing", "balance"]).stdout)
    assert data["cycleStart"] == "2026-01-01"
    assert "nextRenewal" not in data


@pytest.mark.parametrize("asset", ["no-equals-sign", "=path-only"])
def test_a_malformed_asset_is_a_usage_error(asset):
    result = runner.invoke(
        app,
        ["creatives", "upload-custom", "--advertiser-id", "1", "--name", "n",
         "--html-snippet", "<b/>", "--asset", asset],
    )
    assert result.exit_code == 2
    assert result.stderr.startswith("Error: --asset")
    assert "VALIDATION_ERROR" not in result.output


def test_disconnect_gam_revokes_on_the_server(server):
    seen = server(lambda r: httpx.Response(200, json={"data": {"revoked": True}, "error": None}))
    assert runner.invoke(app, ["auth", "disconnect-gam", "--yes"]).exit_code == 0
    assert [(r.method, r.url.path) for r in seen] == [("DELETE", "/api/auth/gam/revoke")]
