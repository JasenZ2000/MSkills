---
name: algbank-setup
description: Initialize, locate, and verify an isolated Algorithm Skill Bank Runtime for professional Skills; use when a required algokit command or optional dependency is missing, and never to process the domain data itself.
metadata:
  tool_contract_version: "1"
  skill_version: "0.1.0"
---

# Algorithm Skill Bank Setup

## Purpose and boundaries

Use this Skill to discover or initialize a compatible per-user Skill Bank Runtime. It works before `algokit` is installed: the bootstrap helper uses Python's standard library and delegates package installation to the repository's existing `scripts/install_runtime.py`.

This is setup/diagnosis for Runtime availability, not a replacement for `algbank-doctor` (read-only detailed diagnostics) or a professional Skill (domain operation). It does not create Server Profiles, install Codex, change Codex authentication, edit PATH/Conda/system Python, or install arbitrary dependencies. A missing Profile is unrelated to local capabilities and must not block local work.

## Capability selection

Start with the requested professional Skill/task and inspect its declared prerequisites. Currently supported capabilities:

- `core`: `algorithm-tools` CLI, Tool Contract V1, `doctor`, and `config validate`.
- `video`: `core` plus the `video` CLI commands and importable OpenCV dependency from `algorithm-tools[video]`.

Do not guess requirements for other future Skills. If a requested capability is not listed, ask its maintainer for the declared package extra/command contract before installing anything.

## Workflow

1. Locate this Skill's bundled `scripts/setup.py`. It finds the checkout's standard-library bootstrap helper, or uses a source checkout recorded by the optional user-level installer. If no checkout/helper can be found, ask the user to open/provide the Skill Bank checkout; do not reconstruct or copy an installer.
2. Check the Python interpreter that will launch the standard-library bootstrap (`python --version` or the explicit interpreter path). The setup helper requires Python >=3.9; if it is older, stop and report `python_too_old` with the minimum version. Do not switch/modify Conda, system Python, or PATH; ask the user to choose an already available compatible interpreter.
3. Run a read-only plan/check for the required capability. Example from the checkout:

   ```powershell
   python .agents/skills/algbank-setup/scripts/setup.py --capability video
   ```

   Omit `--capability video` for core only. The default is plan-only and emits JSON. For a pure lookup without an installation plan use `--check`. The helper probes, in order, the saved Runtime record, the existing user-level install record, explicit `ALGBANK_CLI`, PATH, and conventional per-user Runtime locations (including legacy `runtime-*` venvs). It does not scan arbitrary drives.
4. Verify JSON reports `selected_runtime.compatible=true`, Tool Contract V1, required capabilities, commands, and dependencies. `doctor_status=needs_configuration` / missing Profile is acceptable for explicit local work. Do not treat it as Runtime failure.
5. If the action is `already_ready`, do not install or rewrite anything. If it proposes `reuse` or `install`, show the chosen CLI or new venv target, Python bootstrap interpreter, capability/dependency set, network package installation (when applicable), and registry path. Ask the user for explicit authorization before applying. Never interpret the request to process data as permission to install software.
6. After authorization, apply only the exact reviewed plan, preserving its `action` and `planned_target` values:

   ```powershell
   python .agents/skills/algbank-setup/scripts/setup.py --capability video --apply --expected-action install --expected-target "<exact planned_target from JSON>"
   ```

   Use `reuse` instead of `install` when the reviewed plan says so. If the plan changed, stop and present the new plan; do not silently install a different Runtime.
7. Continue the original professional task in the same conversation only if Setup returns `status=ready`. For a new conversation, resolve it again using Setup's read-only check; the per-user Runtime record makes the CLI discoverable without `ALGBANK_CLI` or PATH changes.
8. On `install_failed`, `post_install_verification_failed`, `registration_failed`, or any nonzero exit, report the exact stage and do not claim Setup succeeded. The installer may leave a newly created venv for inspection; never overwrite/delete it or blindly retry the same path. Re-plan first.

## Reuse and safety rules

- Reuse only a CLI that passes version JSON, Tool Contract V1, `doctor --json`, required command checks, and required optional dependency imports.
- Do not upgrade, mutate, or overwrite an existing Runtime. If it lacks a requested extra, preserve it and plan a separate venv.
- New environments go under the OS per-user Skill Bank Runtime data directory. The helper invokes the existing installer using the Python interpreter that launched it; package installation occurs inside the new venv, not in that bootstrap interpreter.
- The Runtime record contains only local paths, versions, capabilities, and verification time; it contains no credentials or media data. Writes are atomic and scoped to the current user.
- Setup performs no Server Profile creation, network service call, GPU work, or domain data operation. Installing the video extra may download packages through pip after user approval.

## Result interpretation

`ready` means the requested CLI contract, commands, and dependencies were independently probed and the Runtime path is recorded (or was already recorded). It does not prove that every codec or external service works. Report `selected_runtime.cli_path`, Python/tool/OpenCV versions, capabilities, `configuration_status`, and any `doctor_status` separately. Then hand back to the requested professional Skill.
