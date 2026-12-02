from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("eval_runner", ROOT / "scripts/eval/run_case.py")
runner = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(runner)


def test_eval_runner_preserves_single_case_and_checks_events_and_artifacts(tmp_path):
    cwd = tmp_path / "workspace"
    cwd.mkdir()
    (cwd / "out.json").write_text("{}", encoding="utf-8")
    fake = tmp_path / "fake_codex.py"
    fake.write_text(
        "import json; print(json.dumps({'type':'item.completed','item':{'type':'command_execution','command':'algokit video scan'}})); print(json.dumps({'type':'turn.completed'}))",
        encoding="utf-8",
    )
    result = runner.run_case(case_id="scan", prompt="scan", cwd=cwd,
                             evidence_root=tmp_path / "evidence", codex=str(fake),
                             expected_tool="algokit video scan", expected_files=["out.json"],
                             runtime_version="0.1", codex_version="test", repo_root=ROOT)
    assert result["status"] == "PASS"
    assert result["agent_turn_observed"] and result["tool_event_count"] == 1
    assert (tmp_path / "evidence/scan/stdout.jsonl").is_file()
    assert json.loads((tmp_path / "evidence/scan/result.json").read_text())["status"] == "PASS"


def test_eval_runner_marks_empty_rc1_as_blocked_and_keeps_stderr(tmp_path):
    fake = tmp_path / "fail.py"
    fake.write_text("import sys; print('startup detail', file=sys.stderr); sys.exit(1)", encoding="utf-8")
    work = tmp_path / "workspace"
    work.mkdir()
    result = runner.run_case(case_id="blocked", prompt="test", cwd=work,
                             evidence_root=tmp_path / "evidence", codex=str(fake), repo_root=ROOT)
    assert result["status"] == "BLOCKED"
    assert "startup detail" in (tmp_path / "evidence/blocked/stderr.txt").read_text()
