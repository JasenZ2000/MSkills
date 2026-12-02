"""Single CLI entry point for Algorithm Skill Bank tools."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from algorithm_tools import TOOL_CONTRACT_VERSION, __version__
from algorithm_tools.config import resolve_config_path, runtime_info, validate_config


def _json(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, sort_keys=True))


def _codex_info() -> dict[str, Any]:
    executable = shutil.which("codex")
    if not executable:
        return {"available": False, "version": None}
    try:
        result = subprocess.run(
            [executable, "--version"], capture_output=True, text=True, timeout=3, check=False
        )
        output = (result.stdout or result.stderr).strip()
        match = re.search(r"(?:codex-cli\s+)?(\d+\.\d+\.\d+)", output)
        return {
            "available": result.returncode == 0,
            "version": match.group(1) if match else (output[:80] or None),
        }
    except (OSError, subprocess.TimeoutExpired):
        return {"available": False, "version": None}


def _skill_scopes() -> list[str]:
    scopes: list[str] = []
    project = Path.cwd().resolve()
    for base in (project, *project.parents):
        candidate = base / ".agents" / "skills" / "algbank-doctor" / "SKILL.md"
        if candidate.is_file():
            scopes.append("project")
            break
    return scopes


def _config_status(explicit: str | None) -> dict[str, Any]:
    path, source = resolve_config_path(explicit)
    if not path.exists():
        return {
            "status": "missing",
            "source": source,
            "hint": "Create a per-user config or pass --config; no server paths are assumed.",
        }
    try:
        info = validate_config(path)
        return {"status": "valid", "source": source, **info}
    except ValueError as exc:
        return {"status": "invalid", "source": source, "error": str(exc)}


def _doctor(config: str | None) -> dict[str, Any]:
    scopes = _skill_scopes()
    config_info = _config_status(config)
    return {
        "schema_version": 1,
        "tool_contract_version": TOOL_CONTRACT_VERSION,
        "tool_version": __version__,
        "runtime": runtime_info(),
        "codex": _codex_info(),
        "skill": {"name": "algbank-doctor", "found_on_disk": bool(scopes), "scopes": scopes},
        "configuration": config_info,
        "status": "ready" if config_info["status"] == "valid" else "needs_configuration",
    }


def _print_doctor_text(result: dict[str, Any]) -> None:
    print(f"Algorithm Skill Bank tool: {result['tool_version']} (contract {result['tool_contract_version']})")
    print(f"Python: {result['runtime']['python_version']} ({result['runtime']['os']})")
    codex = result["codex"]
    print(f"Codex CLI: {codex['version'] if codex['available'] else 'not found'}")
    skill = result["skill"]
    print(f"algbank-doctor Skill file: {'found (' + ', '.join(skill['scopes']) + ')' if skill['found_on_disk'] else 'not found in project/user skill locations'}")
    config = result["configuration"]
    if config["status"] == "valid":
        print(f"Configuration: valid (profile: {config['profile_name']})")
    elif config["status"] == "missing":
        print("Configuration: missing; configure only if this workflow needs a server profile.")
    else:
        print(f"Configuration: invalid ({config['error']})")
    print(f"Diagnostic status: {result['status']}")


def _add_json_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="algokit", description="Algorithm Skill Bank tools")
    commands = parser.add_subparsers(dest="command", required=True)

    version = commands.add_parser("version", help="Show package and tool-contract versions")
    _add_json_option(version)

    doctor = commands.add_parser("doctor", help="Read-only runtime and configuration diagnostics")
    doctor.add_argument("--config", help="Optional path to a user-local JSON config")
    _add_json_option(doctor)

    config = commands.add_parser("config", help="Inspect runtime configuration")
    config_commands = config.add_subparsers(dest="config_command", required=True)
    validate = config_commands.add_parser("validate", help="Validate a JSON Server Profile config")
    validate.add_argument("--config", help="Config path (defaults to ALGBANK_CONFIG or user config)")
    _add_json_option(validate)
    video = commands.add_parser("video", help="Scan, extract and deduplicate video/image data")
    vc = video.add_subparsers(dest="video_command", required=True)
    scan = vc.add_parser("scan", help="Scan video files and report metadata")
    scan.add_argument("input"); scan.add_argument("--no-recursive", action="store_true"); _add_json_option(scan)
    for action in ("extract", "preprocess"):
        sub = vc.add_parser(action, help=f"Extract video frames ({action})")
        sub.add_argument("input"); sub.add_argument("--output", required=True)
        sub.add_argument("--mode", choices=("time", "frame"), required=True)
        sub.add_argument("--interval", type=float, required=True, help="Seconds for time mode; frames for frame mode")
        sub.add_argument("--no-recursive", action="store_true")
        if action == "preprocess": sub.add_argument("--dedup", choices=("none", "file", "pixel"), default="none")
        _add_json_option(sub)
    dedup_parser = vc.add_parser("dedup", help="Identify exact file or pixel-identical images; never deletes")
    dedup_parser.add_argument("input"); dedup_parser.add_argument("--output", required=True)
    dedup_parser.add_argument("--mode", choices=("file", "pixel"), default="file")
    dedup_parser.add_argument("--no-recursive", action="store_true"); _add_json_option(dedup_parser)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "video":
        from algorithm_tools.video import VideoError, scan, extract, dedup, preprocess
        try:
            if args.video_command == "scan": result = {"schema_version": 1, "tool_contract_version": TOOL_CONTRACT_VERSION, "tool_version": __version__, "skill": "data-video-preprocess", "skill_version": __version__, **scan(args.input, not args.no_recursive)}
            elif args.video_command == "dedup": result = dedup(args.input, args.output, not args.no_recursive, args.mode)
            elif args.video_command == "extract": result = extract(args.input, args.output, args.mode, args.interval, not args.no_recursive)
            else: result = preprocess(args.input, args.output, args.mode, args.interval, not args.no_recursive, args.dedup)
            _json(result)
            return 0 if result.get("status", "succeeded") == "succeeded" else 1
        except (VideoError, OSError, ValueError) as exc:
            _json({"ok": False, "error": str(exc), "tool_contract_version": TOOL_CONTRACT_VERSION})
            return 2

    if args.command == "version":
        result = {
            "tool": "algorithm-tools",
            "version": __version__,
            "tool_contract_version": TOOL_CONTRACT_VERSION,
        }
        _json(result) if args.json else print(f"algorithm-tools {__version__} (contract {TOOL_CONTRACT_VERSION})")
        return 0

    if args.command == "doctor":
        result = _doctor(args.config)
        _json(result) if args.json else _print_doctor_text(result)
        return 0

    if args.command == "config" and args.config_command == "validate":
        path, source = resolve_config_path(args.config)
        try:
            result = {"ok": True, "source": source, **validate_config(path)}
            _json(result) if args.json else print(f"Configuration valid (profile: {result['profile_name']})")
            return 0
        except ValueError as exc:
            result = {"ok": False, "source": source, "error": str(exc)}
            _json(result) if args.json else print(f"Configuration invalid: {exc}", file=sys.stderr)
            return 2

    parser.error("unsupported command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())


