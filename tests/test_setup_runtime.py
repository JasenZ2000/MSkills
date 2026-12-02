from __future__ import annotations

import ast
import json
import runpy
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
setup_runtime = runpy.run_path(str(ROOT / "scripts" / "setup_runtime.py"))


def test_bootstrap_entrypoints_parse_with_python39_grammar():
    # The bootstrap must remain usable before the separately managed Runtime exists.
    for source in (ROOT / "scripts" / "setup_runtime.py",
                   ROOT / ".agents" / "skills" / "algbank-setup" / "scripts" / "setup.py"):
        ast.parse(source.read_text(encoding="utf-8"), filename=str(source), feature_version=(3, 9))


def _candidate(cli: Path, python: Path | None = None, capabilities=("core", "video")):
    return {
        "cli_path": str(cli),
        "python_path": str(python) if python else None,
        "compatible": True,
        "reason": None,
        "tool_version": "0.1.0",
        "tool_contract_version": 1,
        "python_version": "3.12.11",
        "doctor_status": "needs_configuration",
        "configuration_status": "missing",
        "capabilities": list(capabilities),
        "opencv_version": "4.14.0" if "video" in capabilities else None,
    }


def test_probe_accepts_missing_profile_but_checks_video_command_and_dependency(tmp_path, monkeypatch):
    cli = tmp_path / ("algokit.exe" if __import__("os").name == "nt" else "algokit")
    python = tmp_path / ("python.exe" if __import__("os").name == "nt" else "python")
    cli.touch(); python.touch()
    setup = setup_runtime
    def fake_run(command, timeout=15):
        if command[1:3] == ["version", "--json"]:
            return subprocess.CompletedProcess(command, 0, '{"tool":"algorithm-tools","version":"0.1.0","tool_contract_version":1}', "")
        if command[1:3] == ["doctor", "--json"]:
            return subprocess.CompletedProcess(command, 0, '{"tool_contract_version":1,"status":"needs_configuration","configuration":{"status":"missing"},"runtime":{"python_version":"3.12.11"}}', "")
        if "-c" in command:
            return subprocess.CompletedProcess(command, 0, "4.14.0\n", "")
        return subprocess.CompletedProcess(command, 0, "usage", "")
    monkeypatch.setitem(setup["_probe"].__globals__, "_run", fake_run)
    result = setup["_probe"](str(cli), str(python), {"core", "video"})
    assert result["compatible"] is True
    assert result["doctor_status"] == "needs_configuration"
    assert result["capabilities"] == ["core", "video"]


def test_probe_rejects_missing_optional_video_dependency(tmp_path, monkeypatch):
    cli = tmp_path / ("algokit.exe" if __import__("os").name == "nt" else "algokit")
    python = tmp_path / ("python.exe" if __import__("os").name == "nt" else "python")
    cli.touch(); python.touch()
    def fake_run(command, timeout=15):
        if command[1:3] == ["version", "--json"]:
            return subprocess.CompletedProcess(command, 0, '{"tool":"algorithm-tools","version":"0.1.0","tool_contract_version":1}', "")
        if command[1:3] == ["doctor", "--json"]:
            return subprocess.CompletedProcess(command, 0, '{"tool_contract_version":1,"status":"needs_configuration","configuration":{"status":"missing"}}', "")
        if "-c" in command:
            return subprocess.CompletedProcess(command, 1, "", "ModuleNotFoundError")
        return subprocess.CompletedProcess(command, 0, "usage", "")
    monkeypatch.setitem(setup_runtime["setup"].__globals__, "_run", fake_run)
    result = setup_runtime["_probe"](str(cli), str(python), {"core", "video"})
    assert not result["compatible"]
    assert result["reason"] == "missing_capability"
    assert "core" in result["capabilities"] and "video" not in result["capabilities"]


def test_plan_is_read_only_and_reports_exact_install_target(tmp_path, monkeypatch):
    state = tmp_path / "new-user-state"
    registry = state / "runtime.json"
    runtime_root = tmp_path / "runtimes"
    monkeypatch.setitem(setup_runtime["setup"].__globals__, "_discover", lambda *_: (None, []))
    args = __import__("argparse").Namespace(capability=["video"], state_dir=state,
        registry=registry, runtime_root=runtime_root, check=False, apply=False,
        expected_action=None, expected_target=None)
    result, code = setup_runtime["setup"](args)
    assert code == 0 and result["action"] == "install"
    assert result["requested_capabilities"] == ["core", "video"]
    assert result["profile_required"] is False
    assert not state.exists() and not runtime_root.exists()


def test_apply_reuses_compatible_runtime_and_persists_record(tmp_path, monkeypatch):
    cli = tmp_path / ("algokit.exe" if __import__("os").name == "nt" else "algokit")
    cli.touch()
    selected = _candidate(cli)
    monkeypatch.setitem(setup_runtime["setup"].__globals__, "_discover", lambda *_: (selected, [selected]))
    state = tmp_path / "state"
    registry = state / "runtime.json"
    args = __import__("argparse").Namespace(capability=["video"], state_dir=state,
        registry=registry, runtime_root=tmp_path / "runtimes", check=False, apply=False,
        expected_action=None, expected_target=None)
    plan, _ = setup_runtime["setup"](args)
    args.apply = True; args.expected_action = plan["action"]; args.expected_target = plan["planned_target"]
    result, code = setup_runtime["setup"](args)
    assert code == 0 and result["status"] == "ready" and result["registered"]
    saved = json.loads(registry.read_text(encoding="utf-8"))
    assert saved["runtime"]["cli_path"] == str(cli.resolve())
    assert saved["runtime"]["source_root"] == str(ROOT)


def test_apply_install_uses_existing_installer_and_verifies_before_registration(tmp_path, monkeypatch):
    state = tmp_path / "state"
    runtime_root = tmp_path / "runtimes"
    monkeypatch.setitem(setup_runtime["setup"].__globals__, "_discover", lambda *_: (None, []))
    bin_name = "Scripts" if __import__("os").name == "nt" else "bin"
    cli_name = "algokit.exe" if __import__("os").name == "nt" else "algokit"
    python_name = "python.exe" if __import__("os").name == "nt" else "python"
    def fake_run(command, timeout=15):
        if "install_runtime.py" in " ".join(command):
            target = Path(command[command.index("--venv") + 1])
            (target / bin_name).mkdir(parents=True)
            (target / bin_name / cli_name).touch()
            (target / bin_name / python_name).touch()
            return subprocess.CompletedProcess(command, 0, "installed", "")
        return subprocess.CompletedProcess(command, 0, "", "")
    monkeypatch.setitem(setup_runtime["setup"].__globals__, "_run", fake_run)
    monkeypatch.setitem(setup_runtime["setup"].__globals__, "_probe", lambda cli, python, requested: _candidate(Path(cli), Path(python)))
    args = __import__("argparse").Namespace(capability=["video"], state_dir=state,
        registry=state / "runtime.json", runtime_root=runtime_root, check=False, apply=False,
        expected_action=None, expected_target=None)
    plan, _ = setup_runtime["setup"](args)
    args.apply = True; args.expected_action = plan["action"]; args.expected_target = plan["planned_target"]
    result, code = setup_runtime["setup"](args)
    assert code == 0 and result["status"] == "ready"
    assert Path(result["selected_runtime"]["environment_root"]).is_dir()
    assert json.loads((state / "runtime.json").read_text(encoding="utf-8"))["runtime"]["capabilities"] == ["core", "video"]


def test_failed_installer_does_not_register_runtime(tmp_path, monkeypatch):
    state = tmp_path / "state"
    monkeypatch.setitem(setup_runtime["setup"].__globals__, "_discover", lambda *_: (None, []))
    monkeypatch.setitem(setup_runtime["setup"].__globals__, "_run", lambda command, timeout=15: subprocess.CompletedProcess(command, 1, "", "pip failed"))
    args = __import__("argparse").Namespace(capability=["core"], state_dir=state,
        registry=state / "runtime.json", runtime_root=tmp_path / "runtimes", check=False, apply=False,
        expected_action=None, expected_target=None)
    plan, _ = setup_runtime["setup"](args)
    args.apply = True; args.expected_action = plan["action"]; args.expected_target = plan["planned_target"]
    result, code = setup_runtime["setup"](args)
    assert code != 0 and result["status"] == "install_failed"
    assert not (state / "runtime.json").exists()


def test_apply_stops_if_plan_target_changed(tmp_path, monkeypatch):
    state = tmp_path / "state"
    monkeypatch.setitem(setup_runtime["setup"].__globals__, "_discover", lambda *_: (None, []))
    args = __import__("argparse").Namespace(capability=["core"], state_dir=state,
        registry=state / "runtime.json", runtime_root=tmp_path / "runtimes", check=False, apply=True,
        expected_action="install", expected_target="different-target")
    result, code = setup_runtime["setup"](args)
    assert code == 3 and result["status"] == "plan_changed"
    assert not (state / "runtime.json").exists()


def test_optional_user_level_setup_installation_tracks_checkout(tmp_path):
    install = runpy.run_path(str(ROOT / "scripts" / "install_skills.py"))["install"]
    home = tmp_path / "isolated-home"
    manifest = install(ROOT, home, include_setup=True)
    names = {item["name"] for item in manifest["skills"]}
    assert names == {"algbank-doctor", "data-video-preprocess", "algbank-setup"}
    assert manifest["source_root"] == str(ROOT)
    installed_setup = home / ".agents/skills/algbank-setup/scripts/setup.py"
    assert installed_setup.is_file()
    assert "setup_runtime.py" in installed_setup.read_text(encoding="utf-8")
