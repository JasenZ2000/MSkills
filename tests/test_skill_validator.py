from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate_skills.py"
SKILLS = ROOT / ".agents" / "skills"


def test_repository_skills_pass_static_validation():
    result = subprocess.run(
        [sys.executable, str(VALIDATOR), "--skills-dir", str(SKILLS)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "validated 2 Skill" in result.stdout


def test_validator_rejects_directory_name_mismatch(tmp_path):
    folder = tmp_path / "wrong-folder"
    folder.mkdir()
    (folder / "SKILL.md").write_text(
        "---\nname: another-skill\ndescription: A clear description.\n---\n# Body\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, str(VALIDATOR), "--skills-dir", str(tmp_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "must match directory" in result.stderr

