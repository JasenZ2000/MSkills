# Contributing

## Scope

Contributions belong in this independent Skill Bank. Do not edit reference repositories, unrelated R&D projects, source datasets or model weights. Begin with a concrete user workflow; avoid speculative placeholder Skills and shared abstractions without two real consumers.

## Adding/updating a Skill

1. Read `AGENTS.md`, `docs/skill-spec.md`, `docs/tool-spec.md` and `docs/security.md`.
2. Create one narrowly scoped `.agents/skills/<skill-name>/SKILL.md` using the approved frontmatter. Keep the directory name equal to its frontmatter name.
3. State triggers and non-triggers, required inputs, stable CLI, output/run evidence, safety gates and recovery behavior.
4. Put deterministic reusable code in `algorithm_tools`, not the Skill body or a personal script. Add a machine-readable contract only where it improves validation/interoperability.
5. Add positive/negative routing evals and tool tests with synthetic or approved fixtures. No ordinary test may call GPU, private server or production API.
6. Run `python scripts/validate_skills.py` and the applicable pytest/eval checks. Report any skipped external test.

## Tool and dependency changes

Every new runtime dependency needs a concrete use case, version bounds/lock, license review, Windows/Linux compatibility check and failure-mode documentation. Changes to CLI arguments, schemas or run status are API changes; preserve compatibility or document migration. Do not add database, web service, scheduler, Harness or asset registry without an approved architecture change.

## Data and credentials

Never commit private paths, hostnames, account names, tokens, test datasets, model weights, generated user content or run output. Keep examples synthetic. Source input is read-only by default. Any operation that writes remotely, overwrites, deletes, uploads or consumes shared GPU resources requires clear preview and user confirmation.

## Versioning and release

Use semantic versioning for the package/repository release after Phase 1C defines the process. Pin shared installs to immutable tags/releases, not a moving branch. Release notes should identify Skills, CLI/contracts and required migrations. Preserve runtime profiles and run records across upgrades. Rollback means reinstalling a prior code version; do not delete data or records.

## Review checklist

- Does the Skill have one clear purpose and useful negative routing cases?
- Is implementation in shared code where deterministic/reusable?
- Are CLI input/output and errors stable and documented?
- Are source data and credentials protected?
- Are run state and output provenance sufficient for the task?
- Are dependencies justified and tests offline by default?
- Are platform paths/URLs placeholders rather than invented real values?
- Did the change avoid reference repos and unrelated projects?



## Agent Skill Eval

For a real Codex evaluation, use `scripts/eval/run_case.py` one case per invocation. Each case must have a unique ID, isolated writable workspace, explicit expected CLI/tool behavior and filesystem assertions. Do not use one batched prompt for unrelated cases. Preserve JSONL/stderr/exit code even on failure; `BLOCKED` is not a pass and RC 1 with empty JSONL is not by itself evidence of an authentication failure. Do not put credentials or unsanitized production paths into committed evidence. Runner unit tests are not a substitute for a real Agent run.


## Skill Engineering

新 Skill 必须从实际源代码、接口文档或经确认的流程证据开始。提交前说明 Skill 与既有能力的重叠检查、Independent Tool/Service Client/Framework Adapter/Guidance-only 边界选择、正负触发、Tool Test 与 Skill Eval。未知协议、参数、阈值和破坏性行为标为待确认，不凭空补齐；未执行的测试标为 NOT TESTED。使用隔离 synthetic/mock 数据，禁止把生产日志、凭证、权重或个人路径纳入 Skill/eval。
