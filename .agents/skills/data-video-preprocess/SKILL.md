---
name: data-video-preprocess
description: Scan videos, extract frames by time or frame interval, and identify exact or pixel-identical duplicate images using algokit. Use for video dataset preparation; not for video editing, near-duplicate semantic filtering, remote/GPU jobs, or deleting files.
metadata:
  tool_contract_version: "1"
  skill_version: "0.1.0"
---

# Data Video Preprocess

Use the versioned `algokit video` commands; do not write ad-hoc extraction scripts.

## Triggers
Use for local video discovery/metadata, frame extraction, repeat-image identification, and a traceable preprocessing run. Do not use for transcoding/editing, remote server operations, GPU scheduling, or visual-near-duplicate decisions.

## Before running
1. Clarify input path, desired output directory, recursive scope, and sampling rule. For interval sampling ask whether the interval means seconds (`--mode time`) or decoded frames (`--mode frame`).
2. Confirm output is a new directory. The tool refuses to overwrite. Source media is read-only.
3. Check `algokit version --json`, `algokit doctor --json`; video support requires the optional `algorithm-tools[video]` runtime extra (for a new isolated environment, `scripts/install_runtime.py --venv NEW_PATH --video`). If `algokit` is not on PATH, use an explicitly configured `ALGBANK_CLI` executable; on Linux user-level installations, the stable launcher is `~/.local/bin/algbank` and reads the CLI path from its installation manifest. The launcher honors `ALGBANK_CLI` as an override. If neither is available, ask the maintainer to expose the isolated runtime CLI; do not silently fall back to another Python environment or import the source tree. Never install into a global/Conda environment without authorization.
4. Use `algokit video scan INPUT --json` for a read-only inventory first when scope or media validity is uncertain.

## Commands
- Scan recursively by default: `algokit video scan INPUT --json`; use `--no-recursive` for direct children only.
- Extract: `algokit video extract INPUT --output NEW_DIR --mode time --interval SECONDS --json` or `--mode frame --interval N`.
- Pipeline: same arguments with `preprocess`; optional `--dedup file|pixel` creates a sibling dedup manifest. No files are deleted.
- Dedup images: `algokit video dedup IMAGE_DIR --output NEW_DIR --mode file|pixel --json`. This records keep/duplicate relationships without removing or copying source data.

Time sampling decodes sequentially and selects the first frame at/after each target time; frame mode selects decoded frame indices 0, N, 2N, etc. Timestamps are frame index / reported FPS; explain this is a nominal timestamp, not a container presentation timestamp. Output names include sorted-video ordinal, stem, and frame index to avoid collisions.

## Dedup semantics
`file` means SHA-256 byte-identical files. `pixel` means decoded pixel arrays exactly identical (same shape and pixel values). Neither identifies visual similarity. Do not choose perceptual/SSIM thresholds or discard candidates without an explicitly approved policy; near-dedup is not implemented.

## Eval cases
See `evals/evals.json`. Unit tests establish CLI/tool behavior. Record an Agent case as passed only when the actual Codex session shows Skill activation, the actual CLI invocation, returned JSON, and independently checked artifacts where applicable.

## Verify and report
Read the JSON result and the output `run-manifest.json` / `dedup-manifest.json`; verify listed files exist and counts/status agree. Report command, sampling semantics, input/output paths, videos/frames/errors, run ID, manifest path, and limitations. A partial/failed status is not success. Decode errors should be reported, not retried with destructive or unapproved conversion.




