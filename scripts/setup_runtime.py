"""Discover, plan, and initialize an isolated Algorithm Skill Bank Runtime.

This bootstrap uses only Python's standard library and works before algokit exists.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_VERSION = 1
CAPABILITIES = {"core", "video"}


def _state_dir() -> Path:
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return base / "AlgorithmSkillBank"
    config = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return config / "algbank"


def _runtime_root(state_dir: Path) -> Path:
    if os.name == "nt":
        return state_dir / "runtimes"
    data = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return data / "algbank" / "runtimes"


def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read JSON record ({path.name}: {type(exc).__name__})") from exc
    if not isinstance(value, dict):
        raise ValueError(f"Invalid JSON record ({path.name}: expected object)")
    return value


def _installation_manifest_paths() -> list[Path]:
    paths = [Path.home() / ".config" / "algbank" / "installation-manifest.json"]
    if os.name == "nt":
        appdata = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        paths.insert(0, appdata / "AlgorithmSkillBank" / "installation-manifest.json")
    else:
        config = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        paths.insert(0, config / "algbank" / "installation-manifest.json")
    return paths


def _candidate_pairs(state_dir: Path, registry: dict[str, Any] | None) -> list[tuple[str, str | None]]:
    pairs: list[tuple[str, str | None]] = []

    def add(cli: Any, python: Any = None) -> None:
        if not isinstance(cli, (str, os.PathLike)) or not str(cli).strip():
            return
        expanded = str(Path(cli).expanduser())
        py = str(Path(python).expanduser()) if isinstance(python, str) and python.strip() else None
        key = os.path.normcase(os.path.abspath(expanded))
        if all(os.path.normcase(os.path.abspath(old[0])) != key for old in pairs):
            pairs.append((expanded, py))

    if registry:
        runtime = registry.get("runtime", {})
        if isinstance(runtime, dict):
            add(runtime.get("cli_path"), runtime.get("python_path"))

    for manifest_path in _installation_manifest_paths():
        try:
            manifest = _read_json(manifest_path)
        except ValueError:
            continue
        if manifest:
            runtime = manifest.get("runtime", {})
            if isinstance(runtime, dict):
                add(runtime.get("cli_path"), runtime.get("python_path"))

    add(os.environ.get("ALGBANK_CLI"))
    add(shutil.which("algokit"))
    add(shutil.which("algbank"))
    if os.name != "nt":
        add(Path.home() / ".local" / "bin" / "algbank")

    legacy_roots = [state_dir]
    if os.name == "nt":
        legacy_roots.append(state_dir / "runtimes")
    else:
        legacy_roots.append(_runtime_root(state_dir))
    for root in legacy_roots:
        if not root.is_dir():
            continue
        for child in sorted(root.iterdir()):
            if not child.is_dir():
                continue
            for bin_dir in (child / "Scripts", child / "bin"):
                cli_name = "algokit.exe" if os.name == "nt" else "algokit"
                cli = bin_dir / cli_name
                python_name = "python.exe" if os.name == "nt" else "python"
                add(cli, bin_dir / python_name)
    return pairs


def _run(command: list[str], timeout: int = 15) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None


def _probe(cli: str, python: str | None, requested: set[str]) -> dict[str, Any]:
    executable = Path(cli).expanduser()
    if not executable.is_file():
        return {"cli_path": str(executable), "compatible": False, "reason": "cli_not_found",
                "capabilities": []}

    version_result = _run([str(executable), "version", "--json"])
    if not version_result or version_result.returncode != 0:
        return {"cli_path": str(executable), "compatible": False, "reason": "version_check_failed",
                "capabilities": []}
    try:
        version = json.loads(version_result.stdout)
    except json.JSONDecodeError:
        return {"cli_path": str(executable), "compatible": False, "reason": "invalid_version_json",
                "capabilities": []}
    if (version.get("tool") != "algorithm-tools" or
            str(version.get("tool_contract_version")) != str(CONTRACT_VERSION)):
        return {"cli_path": str(executable), "compatible": False, "reason": "contract_mismatch",
                "tool_version": version.get("version"), "capabilities": []}

    doctor_result = _run([str(executable), "doctor", "--json"])
    if not doctor_result or doctor_result.returncode != 0:
        return {"cli_path": str(executable), "compatible": False, "reason": "doctor_check_failed",
                "tool_version": version.get("version"), "capabilities": []}
    try:
        doctor = json.loads(doctor_result.stdout)
    except json.JSONDecodeError:
        return {"cli_path": str(executable), "compatible": False, "reason": "invalid_doctor_json",
                "tool_version": version.get("version"), "capabilities": []}
    if str(doctor.get("tool_contract_version")) != str(CONTRACT_VERSION):
        return {"cli_path": str(executable), "compatible": False, "reason": "doctor_contract_mismatch",
                "tool_version": version.get("version"), "capabilities": []}

    capabilities = {"core"}
    for command in ([str(executable), "config", "validate", "--help"],):
        result = _run(command)
        if not result or result.returncode != 0:
            return {"cli_path": str(executable), "compatible": False, "reason": "required_command_missing",
                    "tool_version": version.get("version"), "capabilities": []}

    video_help = _run([str(executable), "video", "scan", "--help"])
    python_path = Path(python).expanduser() if python else _infer_python(executable)
    video_ok = bool(video_help and video_help.returncode == 0 and python_path and python_path.is_file())
    cv2_version = None
    if video_ok:
        probe = _run([str(python_path), "-c", "import cv2; print(cv2.__version__)"])
        video_ok = bool(probe and probe.returncode == 0 and probe.stdout.strip())
        if video_ok:
            cv2_version = probe.stdout.strip().splitlines()[-1][:80]
    if video_ok:
        capabilities.add("video")

    return {
        "cli_path": str(executable.resolve()),
        "python_path": str(python_path.resolve()) if python_path and python_path.is_file() else None,
        "compatible": requested <= capabilities,
        "reason": None if requested <= capabilities else "missing_capability",
        "tool_version": version.get("version"),
        "tool_contract_version": CONTRACT_VERSION,
        "python_version": doctor.get("runtime", {}).get("python_version"),
        "doctor_status": doctor.get("status"),
        "configuration_status": doctor.get("configuration", {}).get("status"),
        "capabilities": sorted(capabilities),
        "opencv_version": cv2_version,
    }


def _infer_python(cli: Path) -> Path | None:
    bin_dir = cli.parent
    names = ("python.exe", "python") if os.name == "nt" else ("python", "python3")
    for name in names:
        candidate = bin_dir / name
        if candidate.is_file():
            return candidate
    return None


def _discover(state_dir: Path, registry: dict[str, Any] | None,
              requested: set[str]) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    inspected = []
    for cli, python in _candidate_pairs(state_dir, registry):
        result = _probe(cli, python, requested)
        inspected.append(result)
        if result.get("compatible"):
            return result, inspected
    return None, inspected


def _package_version() -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*["\']([^"\']+)', text, re.MULTILINE)
    if not match:
        raise ValueError("Cannot determine algorithm-tools version from pyproject.toml")
    return match.group(1)


def _protected(target: Path) -> bool:
    protected = [ROOT.resolve(), Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()]
    conda = os.environ.get("CONDA_PREFIX")
    if conda:
        protected.append(Path(conda).expanduser().resolve())
    return any(target == item or item in target.parents for item in protected)


def _target(runtime_root: Path, capabilities: set[str]) -> Path:
    version = _package_version()
    py_tag = f"py{sys.version_info.major}{sys.version_info.minor}"
    suffix = "-video" if "video" in capabilities else "-core"
    base = runtime_root / f"algorithm-tools-{version}-{py_tag}{suffix}"
    candidate = base
    index = 2
    while candidate.exists():
        candidate = base.with_name(f"{base.name}-{index}")
        index += 1
    if _protected(candidate.resolve()):
        raise ValueError("Planned Runtime path overlaps the repository or an existing Python environment")
    return candidate


def _atomic_write(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temp = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        if os.name != "nt":
            temp.chmod(0o600)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def _registry_value(existing: dict[str, Any] | None, runtime: dict[str, Any]) -> dict[str, Any]:
    record = dict(existing or {})
    if record.get("schema_version", 1) != 1:
        raise ValueError("Unsupported Runtime registry schema; preserved without modification")
    record.update({"schema_version": 1, "distribution": "algorithm-skill-bank", "runtime": runtime})
    return record


def _sanitize(text: str) -> str:
    text = re.sub(r"(?i)(https?://)[^/@\s]+:[^/@\s]+@", r"\1[REDACTED]@", text)
    text = re.sub(r"(?i)(password|token|secret|authorization)([=: ]+)[^\s,;]+",
                  r"\1\2[REDACTED]", text)
    return text[:500]


def _plan(state_dir: Path, runtime_root: Path, registry_path: Path,
          requested: set[str]) -> dict[str, Any]:
    registry = _read_json(registry_path)
    if registry and registry.get("schema_version", 1) != 1:
        raise ValueError("Unsupported Runtime registry schema; preserved without modification")
    selected, inspected = _discover(state_dir, registry, requested)
    if selected:
        action = "reuse"
        target = selected["cli_path"]
    else:
        action = "install"
        target = str(_target(runtime_root, requested))
    current = registry.get("runtime", {}) if registry else {}
    is_current = bool(selected and isinstance(current, dict) and
                      os.path.normcase(os.path.abspath(str(current.get("cli_path", "")))) ==
                      os.path.normcase(os.path.abspath(selected["cli_path"])) and
                      requested <= set(current.get("capabilities", [])))
    return {
        "status": "ready" if selected else "runtime_required",
        "action": "already_ready" if is_current else action,
        "requested_capabilities": sorted(requested),
        "selected_runtime": selected,
        "planned_target": target,
        "registry_path": str(registry_path),
        "inspected_candidates": inspected,
        "requires_user_confirmation": not is_current,
        "profile_required": False,
    }


def setup(args: argparse.Namespace) -> tuple[dict[str, Any], int]:
    requested = {"core", *args.capability}
    state_dir = args.state_dir.expanduser().resolve() if args.state_dir else _state_dir()
    registry_path = args.registry.expanduser().resolve() if args.registry else state_dir / "runtime.json"
    runtime_root = args.runtime_root.expanduser().resolve() if args.runtime_root else _runtime_root(state_dir)
    plan = _plan(state_dir, runtime_root, registry_path, requested)
    if args.check:
        return plan, 0 if plan["status"] == "ready" else 2
    if not args.apply:
        return plan, 0

    if args.expected_action != plan["action"] or args.expected_target != plan["planned_target"]:
        return {**plan, "status": "plan_changed", "message": "No changes made; review the new plan and request approval again."}, 3
    if plan["action"] == "already_ready":
        return {**plan, "status": "ready", "changed": False}, 0

    if plan["action"] == "reuse":
        selected = plan["selected_runtime"]
        runtime = {
            **selected,
            "capabilities": sorted(set(selected["capabilities"]) | requested),
            "verified_at": datetime.now(timezone.utc).isoformat(),
            "source_root": str(ROOT),
        }
        existing = _read_json(registry_path)
        _atomic_write(registry_path, _registry_value(existing, runtime))
        return {**plan, "status": "ready", "changed": True, "registered": True}, 0

    target = Path(plan["planned_target"])
    command = [sys.executable, str(ROOT / "scripts" / "install_runtime.py"), "--venv", str(target)]
    if "video" in requested:
        command.append("--video")
    installed = _run(command, timeout=1800)
    if not installed or installed.returncode != 0:
        detail = "installer could not be started" if installed is None else "installer failed"
        if installed:
            lines = [line.strip() for line in (installed.stderr or installed.stdout).splitlines() if line.strip()]
            if lines:
                detail = _sanitize(lines[-1])
        return {**plan, "status": "install_failed", "changed": False,
                "installer_exit_code": installed.returncode if installed else None,
                "detail": detail,
                "message": "Runtime was not registered. The installer may have left its new venv for inspection."}, 4

    cli_name = "algokit.exe" if os.name == "nt" else "algokit"
    bin_dir = target / ("Scripts" if os.name == "nt" else "bin")
    verified = _probe(str(bin_dir / cli_name), str(bin_dir / ("python.exe" if os.name == "nt" else "python")), requested)
    if not verified.get("compatible"):
        return {**plan, "status": "post_install_verification_failed", "changed": True,
                "selected_runtime": verified,
                "message": "The new Runtime failed required capability checks and was not registered."}, 5
    runtime = {
        **verified,
        "environment_root": str(target),
        "capabilities": sorted(set(verified["capabilities"]) | requested),
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "source_root": str(ROOT),
    }
    try:
        existing = _read_json(registry_path)
        _atomic_write(registry_path, _registry_value(existing, runtime))
    except (OSError, ValueError) as exc:
        return {**plan, "status": "registration_failed", "changed": True,
                "selected_runtime": verified,
                "message": f"Runtime verified but registry was not written ({type(exc).__name__})."}, 6
    return {**plan, "status": "ready", "changed": True, "registered": True,
            "selected_runtime": runtime}, 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capability", action="append", choices=sorted(CAPABILITIES), default=[],
                        help="Required capability; repeat as needed (currently: core, video)")
    parser.add_argument("--check", action="store_true", help="Read-only Runtime discovery and verification")
    parser.add_argument("--apply", action="store_true", help="Apply a previously reviewed plan; requires exact expected values")
    parser.add_argument("--expected-action", choices=("reuse", "install", "already_ready"))
    parser.add_argument("--expected-target", help="Exact target shown by the reviewed plan")
    parser.add_argument("--state-dir", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--registry", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--runtime-root", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.check and args.apply:
        parser.error("--check and --apply are mutually exclusive")
    if args.apply and (not args.expected_action or not args.expected_target):
        parser.error("--apply requires --expected-action and --expected-target from a reviewed plan")
    if sys.version_info < (3, 9):
        print(json.dumps({"status": "python_too_old", "required": ">=3.9"}))
        return 7
    try:
        result, code = setup(args)
    except (OSError, ValueError) as exc:
        result, code = {"status": "error", "message": str(exc)}, 8
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
