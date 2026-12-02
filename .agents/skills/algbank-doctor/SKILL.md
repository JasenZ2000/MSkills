---
name: algbank-doctor
description: Diagnose the Algorithm Skill Bank CLI, compatible tool contract, Codex CLI availability, and local profile configuration. Use when asked to check or troubleshoot the Algorithm Skill Bank installation.
metadata:
  tool_contract_version: "1"
  skill_version: "0.1.1"
---

# Algorithm Skill Bank Doctor

Use this skill only to inspect the local Algorithm Skill Bank runtime. It is read-only: do not install packages, edit configuration, connect to servers, call ComfyUI, or submit jobs. Runtime initialization belongs to `algbank-setup`; Doctor never performs it.

## Procedure

1. Resolve the installed CLI without guessing another Python environment:
   - If `ALGBANK_CLI` is set, invoke that exact executable with `doctor --json` (PowerShell: `& $env:ALGBANK_CLI doctor --json`; POSIX shell: `"$ALGBANK_CLI" doctor --json`).
   - Otherwise use `algokit doctor --json` only if `algokit` is on PATH.
   - For a Linux user-level installation, the manifest-backed launcher is `~/.local/bin/algbank`; invoke it as `~/.local/bin/algbank doctor --json` when present.
   - If none is available, route to `algbank-setup` for a read-only `core` check; use only its verified `selected_runtime.cli_path`. If absent, report that setup authorization is required. Doctor itself never installs or modifies anything.
2. Read the JSON from stdout.
3. Confirm `tool_contract_version` is `1`. If the command is unavailable or the contract differs, report that the Skill and runtime are incompatible; do not guess another executable or install anything.
4. Report the package/Python/Codex versions and the `skill.found_on_disk` result. A Skill file on disk is a discovery-location diagnostic; it is not proof Codex loaded it—the current activation is the evidence for this run.
5. Explain `configuration.status`:
   - `valid`: report the configured profile name only.
   - `missing`: explain that no per-user profile is configured. Do not invent a server path. Local tasks with explicit paths may still work; server-specific tasks need an approved profile.
   - `invalid`: report the validation error and ask the user to correct the local JSON config. Do not rewrite it.
6. End with a concise status and any action the user must take. Do not print secret values or full environment variables.

The tool package is installed separately from this Skill into an isolated Python environment. Do not modify Conda, global Python packages, PATH, or user configuration as part of diagnosis. A missing Server Profile is informational for local tasks; do not confuse it with an unavailable Runtime.
