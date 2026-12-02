---
name: algbank-doctor
description: Diagnose the Algorithm Skill Bank CLI, compatible tool contract, Codex CLI availability, and local profile configuration. Use when asked to check or troubleshoot the Algorithm Skill Bank installation.
metadata:
  tool_contract_version: "1"
---

# Algorithm Skill Bank Doctor

Use this skill only to inspect the local Algorithm Skill Bank runtime. It is read-only: do not install packages, edit configuration, connect to servers, call ComfyUI, or submit jobs.

## Procedure

1. Run `algokit doctor --json` and read the JSON from stdout.
2. Confirm `tool_contract_version` is `1`. If the command is unavailable or the contract differs, report that the Skill and runtime are incompatible; do not guess another executable or install anything.
3. Report the package/Python/Codex versions and the `skill.found_on_disk` result. A Skill file on disk is a discovery-location diagnostic; it is not proof Codex loaded it—the current activation is the evidence for this run.
4. Explain `configuration.status`:
   - `valid`: report the configured profile name only.
   - `missing`: explain that no per-user profile is configured. Do not invent a server path. Local tasks with explicit paths may still work; server-specific tasks need an approved profile.
   - `invalid`: report the validation error and ask the user to correct the local JSON config. Do not rewrite it.
5. End with a concise status and any action the user must take. Do not print secret values or full environment variables.

The tool package is installed separately from this Skill into an isolated Python environment. Do not modify Conda, global Python packages, PATH, or user configuration as part of diagnosis.
