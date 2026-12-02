# Video Skill Eval — Phase 2A

## Fixture/eval definitions

Routing and expected behavior are in `.agents/skills/data-video-preprocess/evals.json`. The fixture for real Codex evaluation was generated synthetically (AVI, 24×24, 5 fps, 5 decoded frames) and was not based on department/customer data. Agent tests ran on Windows with Codex CLI 0.168.0 and the isolated runtime created with `scripts/install_runtime.py --venv NEW_PATH --video` (`algorithm-tools` 0.1.0, OpenCV headless 4.14.0.94; package metadata reports Apache 2.0). No GPU, network service, or scheduler was used.

## Actual Codex runs

| Eval | Result | Evidence |
|---|---|---|
| Explicit Skill routing + read-only scan | **Passed** | A real `codex exec --ephemeral --sandbox read-only` prompt explicitly requested `data-video-preprocess`; the session read the project `SKILL.md`, invoked installed `algokit video scan --json`, and returned the JSON metadata for the synthetic fixture (5 frames, 5 fps, 1.0 s, `status=ok`). |
| Natural-language discovery + frame extraction | **Passed** | A real Codex session without naming the Skill asked in Chinese for video info and every-second-frame extraction. Session logs show it loaded this Skill, found `algokit` from the isolated runtime PATH, ran scan and `video extract --mode frame --interval 2`, then independently checked manifest, output paths, JPEG decoding/dimensions and the source SHA-256. JSON: 3 frames written at indices 0, 2, 4; no errors; `tool_contract_version=1`. Final implementation run (including `skill_version` and input size/mtime identifiers): Run ID `d1ab5973c5ea4e43b017ff6a0d8ef3f6`. Runtime/OpenCV independently verified each JPEG against the corresponding source frame bytes encoded at the configured quality; original source SHA-256 was identical before and after. The generated fixture/output were removed after verification and are not tracked. |

The first natural-language trial used an unavailable sample name; the agent stopped safely without creating outputs. A separate sandbox attempt under the pre-existing ignored `.test-tmp` location hit Windows `Access denied`; rerunning with a workspace-root synthetic fixture succeeded. This exposed that the isolated runtime CLI must be placed on the session PATH (or configured as `ALGBANK_CLI`); no global PATH was changed.

## Offline tool tests

`python -m pytest -q --basetemp .test-tmp/<fresh-test-dir>`: **17 passed** (Windows, Python 3.12.11, OpenCV headless 4.14.0.94). Covered scan metadata, 2/4 fps time sampling, frame sampling and nominal timestamps, exact byte and exact pixel dedup, pipeline manifests, corrupt video/partial status, invalid path/interval, output collisions, duplicate stems, source/output containment, and manifest-to-file consistency. `python scripts/validate_skills.py`: 2 Skills plus template validated. The generated images were checked by tests and a real Agent run.

## Not yet live-evaluated

- Codex Agent choosing time mode separately from frame mode.
- Agent end-to-end `preprocess --dedup` composition.
- Agent response to invalid path/parameter and partial/corrupt input.
- Negative routing for editing/transcoding and near-dedup/deletion requests.

Those tool behaviors have offline tests where applicable, but they are not claimed as live Agent eval passes. Linux, department codecs, and shared-account install are also unverified. Do not treat this small positive set as a release-grade routing benchmark; expand and rerun before broad rollout.


