# algbank-setup — Verification

The behavior suite is `.agents/skills/algbank-setup/evals/evals.json`. Tool tests use subprocess mocks and isolated temporary per-user state; they do not install packages, make network calls, or modify user Runtime configuration.

## Tool verification

| Case | Status | Evidence |
|---|---|---|
| Runtime discovery and video dependency verification | See current pytest result | `tests/test_setup_runtime.py` |
| Missing optional video dependency | See current pytest result | `tests/test_setup_runtime.py` |
| Read-only plan and exact target | See current pytest result | `tests/test_setup_runtime.py` |
| Reuse and persistent registration | See current pytest result | `tests/test_setup_runtime.py` |
| Installer failure does not register | See current pytest result | `tests/test_setup_runtime.py` |
| Plan drift stops apply | See current pytest result | `tests/test_setup_runtime.py` |
| Optional user-level Skill distribution | See current pytest result | `tests/test_setup_runtime.py`, `tests/test_installer.py` |

Real Codex Agent Eval status is recorded below after execution. Never count an unexecuted case as passed.

## Real Agent Eval

| Case | Status | Evidence |
|---|---|---|
| Fresh Codex workspace, video-capability read-only check | **PASS** | Codex CLI 0.168.0; completed Agent turn, two tool events, actual invocation read `SKILL.md` and ran `setup.py --capability video --check`; exit 0. Independently checked the JSON showed a compatible CLI, Tool Contract V1, Python/OpenCV capability, and `needs_configuration` was not treated as blocking local video. No media was processed and no Runtime record was written. Raw JSONL/stderr/result are retained in a local isolated evidence area, not committed. |
| First harness attempt from a workspace without the Skill | NOT AN EVAL | No matching tool invocation; rerun with the Skill installed in the isolated workspace. This is setup correction, not a PASS or product failure. |

The real Agent Eval is read-only and does not demonstrate user-confirmed installation flow. Installer application, reuse registration, plan drift, and failure truthfulness are covered by offline mocked tests; a full real Agent installation Eval remains NOT TESTED to avoid installing/altering a user's persistent environment during this code task.
