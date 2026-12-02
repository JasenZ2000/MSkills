from __future__ import annotations
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts" / "install_runtime.py"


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
