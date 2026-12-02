from __future__ import annotations
import os
import subprocess
import sys
import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts" / "install_runtime.py"
VENV_BIN = "Scripts" if os.name == "nt" else "bin"
CLI_NAME = "algokit.exe" if os.name == "nt" else "algokit"
ALGOKIT = ROOT / ".venv" / VENV_BIN / CLI_NAME


def test_installer_refuses_existing_environment_path(tmp_path):
    existing = tmp_path / "keep-me"
    existing.mkdir()
    marker = existing / "user-file.txt"
    marker.write_text("do not overwrite", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(INSTALLER), "--venv", str(existing)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert marker.read_text(encoding="utf-8") == "do not overwrite"


def test_user_skill_installer_records_manifest_and_runtime(tmp_path):
    import json
    install = __import__("runpy").run_path(str(Path(__file__).resolve().parents[1] / "scripts" / "install_skills.py"))["install"]
    home = tmp_path / "isolated-home"
    cli = ALGOKIT
    manifest = install(Path(__file__).resolve().parents[1], home, str(cli))
    assert {item["name"] for item in manifest["skills"]} == {"algbank-doctor", "data-video-preprocess"}
    assert manifest["runtime"]["cli_path"] == str(cli.resolve())
    assert manifest["runtime"]["tool_version"] == "0.1.0"
    assert all((home / item["path"] / "SKILL.md").is_file() for item in manifest["skills"])
    saved = json.loads((home / ".config/algbank/installation-manifest.json").read_text())
    assert saved == manifest
    assert len(manifest["managed_files"]) >= 3
    launcher = home / manifest["launcher"]
    assert launcher.is_file() and "#!/usr/bin/env python3" in launcher.read_text(encoding="utf-8")
    assert launcher.read_bytes().startswith(b"#!/usr/bin/env python3\n")
    assert b"\r" not in launcher.read_bytes()


def test_user_skill_installer_refuses_collision_without_overwrite(tmp_path):
    install = __import__("runpy").run_path(str(Path(__file__).resolve().parents[1] / "scripts" / "install_skills.py"))["install"]
    source = Path(__file__).resolve().parents[1]
    home = tmp_path / "isolated-home"
    collision = home / ".agents/skills/algbank-doctor"
    collision.mkdir(parents=True)
    original = collision / "SKILL.md"
    original.write_text("user-owned", encoding="utf-8")
    with pytest.raises(ValueError, match="refusing to overwrite"):
        install(source, home)
    assert original.read_text(encoding="utf-8") == "user-owned"
    assert not (home / ".config/algbank/installation-manifest.json").exists()




def test_user_launcher_resolves_manifest_without_venv_activation(tmp_path):
    import json
    import os
    runpy = __import__("runpy")
    installer = runpy.run_path(str(ROOT / "scripts" / "install_skills.py"))["install"]
    home = tmp_path / "isolated-home"
    cli = ALGOKIT
    installer(ROOT, home, str(cli))
    launcher = home / ".local" / "bin" / "algbank"
    env = os.environ.copy()
    env.pop("ALGBANK_CLI", None)
    env["USERPROFILE"] = str(home)
    env["HOME"] = str(home)
    result = subprocess.run([sys.executable, str(launcher), "version", "--json"],
                            capture_output=True, text=True, env=env, check=False)
    assert result.returncode == 0
    assert json.loads(result.stdout)["version"] == "0.1.0"


def test_user_launcher_honors_algbank_cli_override(tmp_path):
    import json
    import os
    installer = __import__("runpy").run_path(str(ROOT / "scripts" / "install_skills.py"))["install"]
    home = tmp_path / "isolated-home"
    default_cli = ALGOKIT
    installer(ROOT, home, str(default_cli))
    launcher = home / ".local" / "bin" / "algbank"
    env = os.environ.copy()
    env["USERPROFILE"] = str(home)
    env["HOME"] = str(home)
    env["ALGBANK_CLI"] = str(default_cli)
    result = subprocess.run([sys.executable, str(launcher), "version", "--json"],
                            capture_output=True, text=True, env=env, check=False)
    assert result.returncode == 0
    assert json.loads(result.stdout)["tool_contract_version"] == 1
