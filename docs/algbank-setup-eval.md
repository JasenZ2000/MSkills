# algbank-setup — Verification

The behavior suite is `.agents/skills/algbank-setup/evals/evals.json`. Tool tests use subprocess mocks and isolated temporary per-user state; they do not install packages, make network calls, or modify user Runtime configuration.

## Tool verification

| Case | Status | Evidence |
|---|---|---|
| Runtime discovery and video dependency verification | **PASS** | Real local Runtime probe: tool 0.1.0, contract 1, Python 3.12.11, OpenCV 4.14.0; missing Profile reported but not treated as blocking. |
| Missing optional video dependency | **PASS** | Mocked import failure is classified as missing capability; does not mutate the candidate. |
| Read-only plan and exact target | **PASS** | Mocked missing Runtime returns a deterministic target and makes no filesystem changes. |
| Reuse and persistent registration | **PASS** | Mocked test plus real CLI integration using a temporary registry; second process/check resolves `already_ready`. |
| Installer failure does not register | **PASS** | Mocked nonzero installer result; no Runtime record is written. |
| Plan drift stops apply | **PASS** | Changed expected action/target exits without writing a record. |
| Optional user-level Skill distribution | **PASS** | `--include-setup` copies Skill/bootstrap and records source checkout; default install remains unchanged. |

Validation command: `python -m pytest -q --basetemp <isolated-temp>` — **35 passed** (8 Setup-specific tests included); `python scripts/validate_skills.py` — 4 Skills and template valid; `python -m compileall -q src scripts tests` and `git diff --check` passed. A real post-Setup local video scan also returned 9 videos, 0 scan errors, with no Server Profile. Real Codex Agent Eval status is recorded below. Never count an unexecuted case as passed.

## Real Agent Eval

| Case | Status | Evidence |
|---|---|---|
| Fresh Codex workspace, video-capability read-only check | **PASS** | Codex CLI 0.168.0; completed Agent turn, two tool events, actual invocation read `SKILL.md` and ran `setup.py --capability video --check`; exit 0. Independently checked the JSON showed a compatible CLI, Tool Contract V1, Python/OpenCV capability, and `needs_configuration` was not treated as blocking local video. No media was processed and no Runtime record was written. Raw JSONL/stderr/result are retained in a local isolated evidence area, not committed. |
| First harness attempt from a workspace without the Skill | NOT AN EVAL | No matching tool invocation; rerun with the Skill installed in the isolated workspace. This is setup correction, not a PASS or product failure. |

The real Agent Eval is read-only and does not demonstrate user-confirmed installation flow. Installer application, reuse registration, plan drift, and failure truthfulness are covered by offline mocked tests; a full real Agent installation Eval remains NOT TESTED to avoid installing/altering a user's persistent environment during this code task.
