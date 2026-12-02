from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def _git_revision(root: Path) -> str:
    try:
        p = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, timeout=5)
        return p.stdout.strip() if p.returncode == 0 else "unknown"
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"


def run_case(*, case_id: str, prompt: str, cwd: Path, evidence_root: Path,
             codex: str = "codex", timeout: int = 300, expected_tool: str | None = None,
             expected_files: list[str] | None = None, forbidden_files: list[str] | None = None,
             runtime_version: str = "unknown", codex_version: str = "unknown",
             repo_root: Path | None = None, require_tool: bool = True) -> dict:
    """Run one isolated Codex case and preserve all evidence, including failures."""
    cwd, evidence_root = cwd.resolve(), evidence_root.resolve()
    if evidence_root == cwd or evidence_root.is_relative_to(cwd):
        raise ValueError("evidence_root must be outside the Agent-writable cwd")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", case_id) or case_id in {".", ".."}:
        raise ValueError("case_id must be a simple filesystem-safe identifier")
    case_dir = evidence_root / case_id
    case_dir.mkdir(parents=True, exist_ok=False)
    (case_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
    executable = [sys.executable, codex] if codex.lower().endswith(".py") else [codex]
    cmd = [*executable, "exec", "--skip-git-repo-check", "--json", "--sandbox", "workspace-write", prompt]
    def _version(command: list[str], fallback: str) -> str:
        if fallback != "unknown":
            return fallback
        try:
            p = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=10, check=False)
            return (p.stdout or p.stderr).strip().splitlines()[0][:300] if p.returncode == 0 and (p.stdout or p.stderr).strip() else fallback
        except (OSError, subprocess.TimeoutExpired):
            return fallback
    actual_codex_version = _version([codex, "--version"], codex_version) if not codex.lower().endswith(".py") else codex_version
    actual_runtime_version = runtime_version
    started = datetime.now(timezone.utc).isoformat()
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, check=False)
        stdout, stderr, rc = proc.stdout, proc.stderr, proc.returncode
        (case_dir / "stdout.jsonl").write_text(stdout, encoding="utf-8")
        (case_dir / "stderr.txt").write_text(stderr, encoding="utf-8")
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        rc = 124
        (case_dir / "stdout.jsonl").write_text(stdout, encoding="utf-8")
        (case_dir / "stderr.txt").write_text(stderr + "\n[eval-runner] timeout\n", encoding="utf-8")
    except OSError as exc:
        stdout, stderr, rc = "", f"{type(exc).__name__}: {exc}", 127
        (case_dir / "stdout.jsonl").write_text("", encoding="utf-8")
        (case_dir / "stderr.txt").write_text(stderr, encoding="utf-8")

    events = []
    for line in stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    event_types = [str(e.get("type", "")) for e in events]
    tool_events = [e for e in events if "tool" in str(e.get("type", "")).lower() or
                   "function_call" in json.dumps(e).lower() or "command_execution" in json.dumps(e).lower()]
    has_turn = any(t in {"turn.completed", "turn_complete", "response.completed"} for t in event_types)
    tool_text = json.dumps(tool_events, ensure_ascii=False)
    tool_ok = (expected_tool.lower() in tool_text.lower()) if expected_tool else bool(tool_events)
    files = {"expected_present": [], "expected_missing": [], "forbidden_present": []}
    def _artifact_path(item: str) -> Path:
        relative = Path(item)
        if relative.is_absolute():
            raise ValueError("artifact assertions must be relative to cwd")
        resolved = (cwd / relative).resolve()
        if not resolved.is_relative_to(cwd):
            raise ValueError("artifact assertion escapes cwd")
        return resolved
    for item in expected_files or []:
        (files["expected_present"] if _artifact_path(item).exists() else files["expected_missing"]).append(item)
    for item in forbidden_files or []:
        if _artifact_path(item).exists():
            files["forbidden_present"].append(item)

    status = "PASS"
    reason = ""
    if rc == 127 or (rc == 1 and not stdout.strip()):
        status, reason = "BLOCKED", "Codex exited before producing JSONL events; inspect stderr/environment/arguments; not inferred to be auth failure."
    elif rc != 0 or not has_turn:
        status, reason = "FAIL", "nonzero exit or no completed Agent turn"
    elif require_tool and not tool_ok:
        status, reason = "FAIL", "no matching actual tool invocation observed"
    elif files["expected_missing"] or files["forbidden_present"]:
        status, reason = "FAIL", "disk artifact assertions failed"
    result = {
        "case_id": case_id, "status": status, "reason": reason,
        "started_utc": started, "ended_utc": datetime.now(timezone.utc).isoformat(),
        "cwd": str(cwd), "command": cmd[:-1] + ["<prompt saved in prompt.txt>"],
        "exit_code": rc, "agent_turn_observed": has_turn, "tool_event_count": len(tool_events),
        "expected_tool_observed": tool_ok if expected_tool else None,
        "event_types": event_types, "artifacts": files,
        "git_revision": _git_revision(repo_root or cwd), "runtime_version": actual_runtime_version,
        "codex_version": actual_codex_version, "evidence_dir": str(case_dir),
    }
    (case_dir / "result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Run and preserve one Codex Skill Eval case")
    p.add_argument("--case", required=True)
    p.add_argument("--prompt", required=True)
    p.add_argument("--cwd", type=Path, required=True)
    p.add_argument("--evidence", type=Path, required=True)
    p.add_argument("--codex", default="codex")
    p.add_argument("--timeout", type=int, default=300)
    p.add_argument("--expected-tool")
    p.add_argument("--allow-no-tool", action="store_true", help="For negative routing cases where no CLI call is correct")
    p.add_argument("--expect-file", action="append", default=[])
    p.add_argument("--forbid-file", action="append", default=[])
    p.add_argument("--runtime-version", default="unknown")
    p.add_argument("--codex-version", default="unknown")
    p.add_argument("--repo-root", type=Path)
    a = p.parse_args(argv)
    result = run_case(case_id=a.case, prompt=a.prompt, cwd=a.cwd, evidence_root=a.evidence,
                      codex=a.codex, timeout=a.timeout, expected_tool=a.expected_tool,
                      expected_files=a.expect_file, forbidden_files=a.forbid_file,
                      runtime_version=a.runtime_version, codex_version=a.codex_version,
                      repo_root=a.repo_root, require_tool=not a.allow_no_tool)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
