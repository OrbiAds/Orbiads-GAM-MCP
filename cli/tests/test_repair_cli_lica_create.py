"""Repair repair-cli-lica-create — `orbiads licas create` (POST /api/gam/licas).

The CLI could list / update / deactivate / delete LICAs but had no way to create one;
`campaigns attach-creatives` failed honestly and pointed to MCP only.
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from orbiads_cli.main import app

runner = CliRunner()


def _patch_licas(client):
    return patch("orbiads_cli.commands.licas.get_client", return_value=client)


def test_create_posts_cartesian_body():
    client = MagicMock()
    client.post.return_value = {"licaKeys": ["10:100", "10:200"], "count": 2}
    with _patch_licas(client):
        result = runner.invoke(
            app,
            [
                "--json",
                "licas",
                "create",
                "--line-item-id",
                "10",
                "--creative-id",
                "100",
                "--creative-id",
                "200",
            ],
        )
    assert result.exit_code == 0, result.output
    client.post.assert_called_once_with(
        "/api/gam/licas",
        json={"lineItemIds": [10], "creativeIds": [100, 200], "status": "ACTIVE"},
    )
    assert "10:200" in result.output


def test_create_relays_weights_sizes_status_and_dry_run():
    client = MagicMock()
    client.post.return_value = {"preview": [], "confirmationToken": "tok"}
    with _patch_licas(client):
        result = runner.invoke(
            app,
            [
                "--json",
                "licas",
                "create",
                "--line-item-id",
                "10",
                "--line-item-id",
                "11",
                "--creative-id",
                "100",
                "--creative-id",
                "200",
                "--weight",
                "60",
                "--weight",
                "40",
                "--size",
                "300x250",
                "--size",
                "728X90",
                "--status",
                "inactive",
                "--dry-run",
            ],
        )
    assert result.exit_code == 0, result.output
    client.post.assert_called_once_with(
        "/api/gam/licas",
        json={
            "lineItemIds": [10, 11],
            "creativeIds": [100, 200],
            "status": "INACTIVE",
            "weights": [60, 40],
            "sizes": [{"width": 300, "height": 250}, {"width": 728, "height": 90}],
            "dryRun": True,
        },
    )


def test_create_with_confirmation_token():
    client = MagicMock()
    client.post.return_value = {"licaKeys": ["10:100"], "count": 1}
    with _patch_licas(client):
        result = runner.invoke(
            app,
            [
                "licas",
                "create",
                "--line-item-id",
                "10",
                "--creative-id",
                "100",
                "--confirmation-token",
                "tok",
            ],
        )
    assert result.exit_code == 0, result.output
    assert client.post.call_args.kwargs["json"]["confirmationToken"] == "tok"


@pytest.mark.parametrize(
    "extra",
    [
        ["--weight", "50"],  # 1 weight for 2 creatives
        ["--size", "300-250"],
        ["--dry-run", "--confirmation-token", "tok"],
    ],
)
def test_invalid_options_exit_2_without_http(extra):
    client = MagicMock()
    with _patch_licas(client):
        result = runner.invoke(
            app,
            [
                "licas",
                "create",
                "--line-item-id",
                "10",
                "--creative-id",
                "100",
                "--creative-id",
                "200",
                *extra,
            ],
        )
    assert result.exit_code == 2, result.output
    assert client.method_calls == []


def test_create_requires_line_item_and_creative():
    client = MagicMock()
    with _patch_licas(client):
        result = runner.invoke(app, ["licas", "create", "--creative-id", "100"])
    assert result.exit_code != 0
    assert client.method_calls == []


def test_attach_creatives_stub_points_to_licas_create():
    client = MagicMock()
    with patch("orbiads_cli.commands.campaigns.get_client", return_value=client):
        result = runner.invoke(
            app, ["campaigns", "attach-creatives", "c1", "12345", "--file", "x.json"]
        )
    assert result.exit_code == 1
    assert "orbiads licas create --line-item-id 12345" in result.output
    assert client.method_calls == []
