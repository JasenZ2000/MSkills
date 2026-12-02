# Capability decision and review

This is an authoring aid, not a second spec. The checkout's `AGENTS.md`, design docs and `CONTRIBUTING.md` govern implementation. Use the existing `templates/skill/SKILL.md` for the actual Skill.

## Choose a boundary

| Evidence in the source | Mode | What to build or reuse | What to test first |
|---|---|---|---|
| Deterministic operation on local files/records; no external executor required | **Independent tool** | Reuse an `algokit` operation if sufficient; otherwise add a focused module/command. Preserve the observed transform, replace hard-coded paths and unsafe writes. | Tiny known inputs and expected outputs, malformed input, no overwrite and correct exit/JSON. |
| API already owns validation/state/execution behind a documented protocol | **Service Client** | Thin adapter around documented requests/responses. Make endpoint/auth injection explicit, set timeouts, distinguish read from side effects, and don't retry ambiguous writes without idempotency guarantees. | Mock transport for request/response mapping, failure/timeout and no accidental live calls. |
| An existing framework owns loading, training, checkpoints or inference | **Framework Adapter** | Translate validated config into the supported interface, pin compatible versions and map state/artifacts; don't reimplement framework internals or invent a scheduler. | Stub executor or config dry validation and artifact mapping; no GPU or training submission. |
| Task is a routing or authoring procedure with no new deterministic operation | **Guidance only** | Instructions and minimal supporting references; no dummy `algokit` command or tool contract. | Routing, review gates and behavior when required evidence is absent. |

For mixed projects, classify the specific requested operation, not the entire repository. Do not create a general adapter framework just to classify the Skill.

## Compact review worksheet

Use this as a checklist in the proposal or review response; it need not become another repository file.

- [ ] **Source:** entry points and `file:line` evidence; required and optional dependencies; side effects; preserve / improve / confirm list. Unknown semantics and compatibility are explicit, not guessed.
- [ ] **Scope:** chosen boundary and reason; positive and similar negative requests; no silent overlap, migration, overwrite or original-source edit.
- [ ] **Interface:** sample CLI/API invocation, units, defaults/precedence, error/exit/JSON behavior and tool contract where relevant; user paths/endpoints remain configurable. Specify output and record format only as needed.
- [ ] **Implementation:** versioned reusable logic, no ad-hoc implementation in a Skill; optional dependencies and lock changes justified; assets and references are minimal, non-sensitive and readable.
- [ ] **Evidence:** Tool Test checks outputs and safety; Skill Eval checks actual decisions plus independently inspected events and artifacts. Record commands, versions, statuses and evidence pointers. For design-only cases, the reviewable design is an artifact; inspect it against source, not just heading or keywords. An expected `NOT TESTED` disclosure is not itself a test of a proposed tool.
- [ ] **Review:** current branch/diff, versions, doc changes and known limits; staged paths checked for data, credentials, environment files, raw logs, generated outputs and references. No commit/publish without the requested authorization.
