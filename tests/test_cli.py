from __future__ import annotations

import json
from pathlib import Path

from algorithm_tools import TOOL_CONTRACT_VERSION, __version__
from algorithm_tools.cli import main


def test_version_json(capsys):
    assert main(["version", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["version"] == __version__ == "0.1.0"
    assert payload["tool_contract_version"] == TOOL_CONTRACT_VERSION == 1


def test_doctor_reports_missing_config_without_failing(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("ALGBANK_CONFIG", str(tmp_path / "absent.json"))
    monkeypatch.chdir(tmp_path)
    assert main(["doctor", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "needs_configuration"
    assert payload["configuration"]["status"] == "missing"
    assert "no server paths are assumed" in payload["configuration"]["hint"]


def test_config_validate_success(tmp_path, capsys):
    config = tmp_path / "profile.json"
    config.write_text(
        json.dumps({"schema_version": 1, "profile": {"name": "test", "data_roots": ["/data"]}}),
        encoding="utf-8",
    )
    assert main(["config", "validate", "--config", str(config), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["profile_name"] == "test"


def test_config_validate_missing_returns_diagnostic(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("ALGBANK_CONFIG", str(tmp_path / "missing.json"))
    assert main(["config", "validate", "--json"]) == 2
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is False
    assert payload["error"] == "Configuration file is missing"


def test_doctor_detects_project_skill(monkeypatch, tmp_path, capsys):
    skill = tmp_path / ".agents" / "skills" / "algbank-doctor" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nname: algbank-doctor\n---\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("ALGBANK_CONFIG", str(tmp_path / "absent.json"))
    assert main(["doctor", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["skill"]["found_on_disk"] is True
    assert payload["skill"]["scopes"] == ["project"]
