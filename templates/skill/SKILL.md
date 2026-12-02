---
name: your-skill-name
description: One sentence describing the task and when Codex should use this skill.
metadata:
  tool_contract_version: "1" # omit if the Skill does not call algorithm-tools
---

# Skill title

## Purpose
Describe one concrete user task and when this Skill does not apply.

## Inputs and preconditions
List required/optional inputs, formats, permissions, and defaults. Never invent server paths or service endpoints.

## Workflow
1. Inspect inputs without modifying originals.
2. Preview planned writes and obtain confirmation when the operation is consequential.
3. Call a documented `algokit` command for deterministic work.
4. Validate the structured output and explain artifacts and limitations.

## Safety and recovery
State read/write behavior, overwrite policy, safe retry behavior, and how to inspect failures.
