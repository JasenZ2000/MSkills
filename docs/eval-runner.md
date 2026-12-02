# Phase 1C.2 Eval Runner

Run one case at a time from a disposable writable directory. Preserve each case under a new evidence root **outside the Agent-writable cwd**; case IDs are filesystem-safe and artifact checks are confined to the supplied `--cwd`.

```powershell
python scripts/eval/run_case.py `
  --case scan-time-001 `
  --cwd <isolated-writable-workspace> `
  --evidence <new-evidence-root> `
  --prompt "Scan <synthetic-input> and report metadata; do not alter inputs." `
  --expected-tool "algokit video scan" `
  --expect-file <relative-artifact-path> `
  --runtime-version 0.1.0
```

The runner invokes `codex exec --skip-git-repo-check --json --sandbox workspace-write`, and writes the exact prompt, stdout JSONL, stderr, command/exit/event metadata and result.json to `<evidence>/<case-id>/`. PASS requires RC 0, a completed turn, the expected real tool event (unless `--allow-no-tool` is explicitly selected for a no-call negative-routing case), and disk assertions. Empty JSONL with RC 1/127 is BLOCKED, not automatically an authentication diagnosis. FAIL and BLOCKED evidence is retained; use a new case ID for retries. Codex version is queried with `codex --version`; Runtime version is supplied explicitly for now because this repo does not define one canonical Runtime locator across OSes.

The runner does not create trusted inputs or infer expected artifacts. Use disposable synthetic fixtures and case-specific assertions; do not run against production data. It does not scrub arbitrary tool output, so evidence directories must be treated as potentially sensitive and reviewed before sharing.
