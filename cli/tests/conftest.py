"""Shared fixtures for OrbiAds CLI tests — Stories 54.7 / 55.9."""

from unittest.mock import MagicMock

import pytest
from typer.testing import CliRunner

from orbiads_cli import config as config_mod
from orbiads_cli import client as client_mod
from orbiads_cli import output as output_mod


@pytest.fixture(autouse=True)
def _isolated_config(tmp_path_factory, monkeypatch):
    """Never read the developer's real ``~/.orbiads``: a fake signed-in config by default."""
    home = tmp_path_factory.mktemp("orbiads-home")
    monkeypatch.setattr(config_mod, "CONFIG_DIR", home)
    monkeypatch.setattr(config_mod, "CONFIG_FILE", home / "config.json")
    monkeypatch.delenv("ORBIADS_API_URL", raising=False)
    config_mod.save({"apiUrl": "https://test.example.com", "token": "t", "refreshToken": "r"})
    output_mod.begin_command(None)


@pytest.fixture
def tmp_config(tmp_path, monkeypatch):
    """Redirect config to a temporary directory for test isolation.

    Patches CONFIG_DIR and CONFIG_FILE so that all config reads/writes
    go to ``tmp_path`` instead of ``~/.orbiads/``.
    """
    monkeypatch.setattr(config_mod, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config_mod, "CONFIG_FILE", tmp_path / "config.json")
    return tmp_path


@pytest.fixture
def authenticated_config(tmp_config):
    """Create a config with a fake token so auth guards pass."""
    config_mod.save({
        "apiUrl": "https://test.example.com",
        "token": "test-token-fake",
        "refreshToken": "test-refresh-fake",
    })
    return tmp_config


@pytest.fixture
def mock_client():
    """Return a MagicMock mimicking OrbiAdsClient.

    Usage::

        def test_something(mock_client):
            mock_client.get.return_value = {"key": "val"}
            with patch("orbiads_cli.commands.foo.get_client", return_value=mock_client):
                ...
    """
    client = MagicMock(spec=client_mod.OrbiAdsClient)
    return client


@pytest.fixture
def runner():
    """Provide a reusable CliRunner instance."""
    return CliRunner()


@pytest.fixture(autouse=True)
def _reset_client_singleton():
    """Reset the client singleton between tests to avoid leaking state."""
    client_mod._singleton = None
    yield
    client_mod._singleton = None
