# Phase 1C.1 Linux user-level distribution evidence

Tested source commit: `72bf0be552b755b48bda496c53abc9b966b567d3`.

| Check | Status | Evidence |
|---|---|---|
| Full Linux pytest | PASS | 24 passed in 2.25s. The snapshot source was added to `PYTHONPATH` so tests imported the tested source rather than an older installed package. |
| Isolated HOME Skill installation | PASS | `algbank-doctor` and `data-video-preprocess` installed; manifest and Skill file assertions passed. |
| Manifest-backed Runtime launcher | PASS | Installer normalized shebang to LF; launcher was executable. With venv not activated and no `ALGBANK_CLI` override, `~/.local/bin/algbank version --json` returned package 0.1.0, contract 1. |
| Linux Codex user-level discovery | NOT TESTED | Latest Codex doctor attempt exited 127 before producing events. Earlier doctor/invalid-path attempts could not locate algokit because they preceded/fell back from the launcher issue; they do not count as successful Agent Eval. |
| Business negative Agent Eval | NOT TESTED | A final batch attempt returned RC 1 with an empty events JSONL and no verifiable turn/tool event; stderr did not identify an authentication error. Missing path, invalid interval, corrupt input, output conflict, unsupported edit/transcode, approximate dedup and deletion safeguards all remain untested. No auth retry was made. |
| Shared-account permissions | NOT TESTED | No shared-account or cross-user permission changes were made. |

Test artifacts and sanitized logs remain in the isolated server test area under `<isolated-test-root>/launcher-smoke-72bf0be-20261202-155826/` and prior `evals/invalid-path/`, plus `<isolated-test-root>/launcher-smoke-72bf0be-20261202-155826/logs/negative-eval/`. No source files were edited by the Linux tester; no production HOME, authentication config, remote APIs, or customer data were touched.
