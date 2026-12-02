# Phase 2B sanitized Linux evidence

- Source snapshot: `301d314a2a14cac1db4fcc6d28a829a162ea6ebc` (`v0.1.0-alpha.1`).
- `media-matrix.jsonl`: 57 JSONL records from the server test run (56 command/assertion events plus summary). It includes synthetic fixture operations, commands, exit codes, structured stdout, manifest checks, and before/after SHA-256 values. All server absolute paths are replaced with `<TEST_ROOT>`.
- `codex-auth-status.jsonl`: redacted setup and authorization-status events only; it contains no transcript or credential. It records why Linux Skill Eval was blocked.
- Raw logs, runtime, fixtures, and outputs remain in the isolated server test directory for maintainer review. No customer data or production media were used.

These files are evidence records, not independent proof beyond the recorded assertions. Re-run the commands on a clean environment before release.
