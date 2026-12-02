# Phase 1C.1 Windows user-level distribution evidence

- Codex CLI 0.168.0; Skill Bank package 0.1.0; tool contract 1.
- Installed from the repository `.agents/skills` source to an isolated HOME. Both `algbank-doctor` and `data-video-preprocess` were read/activated in actual `codex exec --json` sessions launched with an unrelated, non-repository working directory.
- Install command returned 0. A repeated install returned 2 because the installation manifest already exists; SHA-256 of the existing installed `algbank-doctor/SKILL.md` was unchanged. Unit tests additionally verify same-name collision refusal without overwriting user-owned content.
- Manifest records each Skill path/version, Runtime CLI path/version/contract, the stable launcher path, and all managed files. The configured `ALGBANK_CLI` pointed to an isolated Runtime executable and was honored without activating its venv.
- Doctor real Agent run: CLI returned JSON with tool version 0.1.0, contract 1, Codex 0.168.0, `skill.found_on_disk=true`, and configuration `missing`; command exit 0 and Codex turn completed.
- Natural-language video extraction used a synthetic 8-frame, 4-fps MJPEG AVI and sampled every 2 decoded frames. CLI scan/extract events both returned 0; manifest status `succeeded`, 4 frames; independent check found exactly 4 JPEGs, all manifest paths existed, and input SHA-256 was unchanged (`f9f4af340b461398d87af68dd49ded1c3b791756021f003135f1878b9bc1828a`).
- The video run's Codex JSON stream disconnected after all tool events and artifact checks completed, before a final `turn.completed` event; therefore tool/skill/manifest evidence is PASS, while the agent's final prose response is NOT TESTED.
- `codex-user-skill-eval.jsonl` is a minimized, path-redacted summary of the observed Codex JSON events and independent assertions. Full raw transcripts and generated synthetic media remain in the isolated local test HOME for review; this repository stores no private HOME paths, credentials, or generated media.

## Status

| Check | Status |
|---|---|
| Isolated user-level install and manifest | PASS |
| Existing installation/collision safety | PASS |
| Codex discovers `algbank-doctor` from user-level location | PASS |
| Codex natural-language discovers `data-video-preprocess` | PASS |
| Runtime resolution via explicit `ALGBANK_CLI`, no venv activation | PASS |
| Extraction JSON/manifest/files/source hash assertions | PASS |
| Linux launcher operation and shared-account permissions | NOT TESTED |
| Automated update/rollback/uninstall | NOT IMPLEMENTED |
