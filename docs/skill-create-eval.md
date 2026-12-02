# algbank-skill-create — Eval report

Eval suite: `.agents/skills/algbank-skill-create/evals/evals.json` (8 cases). Static Skill validation confirms all 3 project Skills and template. Synthetic fixtures are stored in `tests/fixtures/skill-create/`; they contain no customer data or live endpoints.

## Real Agent execution

| Case | Status | Verification |
|---|---|---|
| dataset-design | **PASS (one real case)** | Codex CLI `0.171.0-alpha.13.2`; isolated writable workspace; `codex exec --skip-git-repo-check --json --sandbox workspace-write`; exit 0, completed Agent turn and 14 tool events. Agent discovered `$algbank-skill-create`, read the fixture/project guidance, and generated `proposal.md`. Independently inspected the on-disk proposal: source line citations, Independent Tool choice, preserved lazy/order/validation semantics, unknown format/coordinate/class-map questions, and Tool Test/Skill Eval plans are present. Synthetic source SHA-256 before and after matches: `300031e4049a9be2f4cefdb2db61ad34971f3da41c6d58ac847588b2b38fd5e4`. |
| video-analysis | NOT TESTED | Eval definition exists; no real Agent run. |
| service-client | NOT TESTED | Eval definition exists; no real Agent run. |
| framework-adapter | NOT TESTED | Eval definition exists; no real Agent run; no framework was run. |
| missing-protocol | NOT TESTED | Eval definition exists; no real Agent run. |
| name-conflict | NOT TESTED | Eval definition exists; no overwrite attempt was executed. |
| untested-honesty | NOT TESTED | Eval definition exists; no real Agent run. |
| existing-skill-not-creator | NOT TESTED | Negative routing case is defined only. |

For `dataset-design`, raw `stdout.jsonl`, `stderr.txt`, `prompt.txt`, and `result.json` are retained in a local isolated evidence directory outside the repository and outside the Agent-writable workspace. The generated proposal and synthetic source were in a sibling disposable workspace. These ephemeral paths are intentionally not committed; the maintainer may inspect them in the current development environment. Eval Runner PASS was supplemented by manual artifact/source-hash review. No production API or training framework was contacted or executed.

The one PASS demonstrates a design-only dataset-analysis path, not the whole Skill. The remaining seven cases must be run independently before claiming broader behavior coverage. Future runner invocations must put `--evidence` outside `--cwd`; the runner rejects evidence inside its writable workspace.
