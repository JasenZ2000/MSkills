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
    assert "validated 4 Skill" in result.stdout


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



def test_skill_creator_eval_suite_references_existing_safe_fixtures():
    import json
    skill = ROOT / ".agents" / "skills" / "algbank-skill-create"
    suite = json.loads((skill / "evals" / "evals.json").read_text(encoding="utf-8"))
    ids = {case["id"] for case in suite["cases"]}
    assert {"video-analysis", "dataset-design", "service-client", "framework-adapter",
            "missing-protocol", "name-conflict", "untested-honesty", "existing-skill-not-creator"} <= ids
    for case in suite["cases"]:
        fixture = case["fixture"]
        if fixture is not None:
            assert (ROOT / "tests" / "fixtures" / "skill-create" / fixture).is_file()
        assert case["artifact"] is None or Path(case["artifact"]).name == case["artifact"]
