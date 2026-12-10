"""Regression coverage for Cloud MCP network environment forwarding."""

from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from seo_runtime import MCP_NETWORK_ENV, mcp_network_environment


def test_network_forwarding_does_not_copy_unrelated_secrets(monkeypatch):
    for name in MCP_NETWORK_ENV:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.example.invalid:3128")
    monkeypatch.setenv("UNRELATED_API_TOKEN", "not-for-the-mcp-process")
    result = mcp_network_environment()
    assert result == {"HTTPS_PROXY": "http://proxy.example.invalid:3128"}
    assert "UNRELATED_API_TOKEN" not in result


def test_project_configuration_forwards_the_reviewed_network_names():
    config = tomllib.loads((ROOT / ".codex/config.toml").read_text())
    assert set(config["mcp_servers"]["free_seo"]["env_vars"]) == set(MCP_NETWORK_ENV)
    assert "env" not in config["mcp_servers"]["free_seo"]
