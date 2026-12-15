"""`orbiads pricing-rules ...` / `orbiads ad-products ...` (REST v1 GA 2026-12).

HTTP is mocked at the client boundary. Reads are one POST; every write is two-step
(dryRun -> {preview, confirmationToken} -> same body + token) and `--yes` only skips the prompt.
"""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from orbiads_cli.main import app

runner = CliRunner()
PREVIEW = {"dryRun": True, "preview": [{}], "confirmationToken": "tok-9"}


def _client():
    c = MagicMock()
    c.post.side_effect = lambda path, json=None, **_: PREVIEW if json.get("dryRun") else {"ok": True}
    return c


def _run(args, client):
    with (
        patch("orbiads_cli.commands.pricing_rules.get_client", return_value=client),
        patch("orbiads_cli.commands.ad_products.get_client", return_value=client),
    ):
        return runner.invoke(app, args)


def _file(tmp_path, data):
    p = tmp_path / "b.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return str(p)


def test_list_is_a_single_read_post(authenticated_config):
    c = _client()
    r = _run(["pricing-rules", "list", "--filter", "status = ACTIVE", "--page-size", "5"], c)
    assert r.exit_code == 0, r.output
    c.post.assert_called_once_with(
        "/api/gam/pricing-rules/list", json={"filter": "status = ACTIVE", "pageSize": 5}
    )


def test_get_sends_the_documented_param_name(authenticated_config):
    c = _client()
    assert _run(["ad-products", "get", "7"], c).exit_code == 0
    c.post.assert_called_once_with("/api/gam/ad-products/get", json={"adProductId": "7"})


def test_create_is_two_step_with_the_token(authenticated_config, tmp_path):
    c = _client()
    body = {"displayName": "x", "pricingSubrules": [{"cpmThresholdType": "FLOOR"}]}
    r = _run(["pricing-rules", "create", "--file", _file(tmp_path, body), "--yes"], c)
    assert r.exit_code == 0, r.output
    assert [(a.args[0], a.kwargs["json"]) for a in c.post.call_args_list] == [
        ("/api/gam/pricing-rules/create", {"pricingRule": body, "dryRun": True}),
        ("/api/gam/pricing-rules/create", {"pricingRule": body, "confirmationToken": "tok-9"}),
    ]


def test_declined_prompt_executes_nothing(authenticated_config):
    c = _client()
    prompts: list[str] = []

    def _decline(message, ctx):
        prompts.append(message)
        return False

    with patch("orbiads_cli.commands._pricing_catalog.confirm", side_effect=_decline):
        _run(["ad-products", "archive", "1", "2"], c)
    assert c.post.call_count == 1 and c.post.call_args.kwargs["json"]["dryRun"] is True
    assert prompts == ["Archive 2 ad product(s)?"]


def test_lifecycle_commands_map_to_batch_routes(authenticated_config):
    expect = {
        ("pricing-rules", "activate"): ("/api/gam/pricing-rules/batch-activate", "pricingRuleIds"),
        ("pricing-rules", "deactivate"): ("/api/gam/pricing-rules/batch-deactivate", "pricingRuleIds"),
        ("pricing-rules", "enable-target-cpm"): ("/api/gam/pricing-rules/batch-enable-target-cpm", "pricingRuleIds"),
        ("ad-products", "archive"): ("/api/gam/ad-products/batch-archive", "adProductIds"),
        ("ad-products", "unarchive"): ("/api/gam/ad-products/batch-unarchive", "adProductIds"),
    }
    for (group, verb), (route, key) in expect.items():
        c = _client()
        assert _run([group, verb, "1", "2", "--yes"], c).exit_code == 0
        assert c.post.call_args_list[0].args[0] == route
        assert c.post.call_args_list[0].kwargs["json"] == {key: ["1", "2"], "dryRun": True}


def test_patch_forwards_the_update_mask(authenticated_config, tmp_path):
    c = _client()
    r = _run(["ad-products", "patch", "4", "--file", _file(tmp_path, {"displayName": "n"}),
              "--update-mask", "displayName", "--yes"], c)
    assert r.exit_code == 0, r.output
    assert c.post.call_args_list[0].kwargs["json"] == {
        "adProductId": "4", "adProduct": {"displayName": "n"}, "updateMask": "displayName", "dryRun": True}


def test_batch_create_requires_a_json_array(authenticated_config, tmp_path):
    c = _client()
    r = _run(["ad-products", "batch-create", "--file", _file(tmp_path, {"a": 1}), "--yes"], c)
    assert r.exit_code == 2
    c.post.assert_not_called()
