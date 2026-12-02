from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_NAMES = ("algbank-doctor", "data-video-preprocess")
MANIFEST_RELATIVE = Path(".config") / "algbank" / "installation-manifest.json"


def install(source_root: Path, home: Path, cli_path: str | None = None, include_setup: bool = False) -> dict:
    source_root = source_root.resolve()
    home = home.expanduser().resolve()
    skills_source = source_root / ".agents" / "skills"
    target_root = home / ".agents" / "skills"
    manifest_path = home / MANIFEST_RELATIVE
    if manifest_path.exists():
        raise ValueError(f"Installation manifest already exists; refusing to overwrite: {manifest_path}")
    tool_version = None
    if cli_path:
        executable = Path(cli_path).expanduser().resolve()
        if not executable.is_file():
            raise ValueError(f"Configured algokit CLI does not exist: {executable}")
        try:
            result = subprocess.run([str(executable), "version", "--json"], capture_output=True,
                                    text=True, timeout=10, check=False)
            version_info = json.loads(result.stdout)
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
            raise ValueError("Unable to query configured algokit CLI version") from exc
        if result.returncode != 0 or str(version_info.get("tool_contract_version")) != "1":
            raise ValueError("Configured algokit CLI is not compatible with Skill contract 1")
        tool_version = version_info.get("version")

    launcher_source = source_root / "scripts" / "algbank.py"
    if not launcher_source.is_file():
        raise ValueError("Missing stable Runtime launcher source")
    launcher_target = home / ".local" / "bin" / "algbank"
    if launcher_target.exists():
        raise ValueError(f"Launcher already exists; refusing to overwrite: {launcher_target}")

    selected = []
    names = (*SKILL_NAMES, "algbank-setup") if include_setup else SKILL_NAMES
    for name in names:
        source = skills_source / name
        if not (source / "SKILL.md").is_file():
            raise ValueError(f"Missing source Skill: {name}")
        target = target_root / name
        if target.exists():
            raise ValueError(f"Target Skill already exists; refusing to overwrite: {target}")
        selected.append((source, target))

    created: list[Path] = []
    try:
        target_root.mkdir(parents=True, exist_ok=True)
        for source, target in selected:
            shutil.copytree(source, target)
            created.append(target)
        launcher_target.parent.mkdir(parents=True, exist_ok=True)
        # Normalize checkout line endings so the POSIX shebang never ends in CRLF.
        launcher_text = launcher_source.read_text(encoding="utf-8")
        with launcher_target.open("w", encoding="utf-8", newline="\n") as launcher_file:
            launcher_file.write(launcher_text)
        launcher_target.chmod(0o755)
        created.append(launcher_target)
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest = {
            "schema_version": 1,
            "distribution": "algorithm-skill-bank",
            "source": "repository .agents/skills",
            "source_root": str(source_root),
            "skills": [
                {"name": target.name, "version": _skill_version(target / "SKILL.md"),
                 "path": str(target.relative_to(home))}
                for _, target in selected
            ],
            "runtime": {"cli_path": str(Path(cli_path).expanduser().resolve()) if cli_path else None,
                        "tool_version": tool_version, "tool_contract_version": "1"},
            "launcher": str(launcher_target.relative_to(home)),
            "managed_files": [
                *[str((target / file.relative_to(target)).relative_to(home))
                  for _, target in selected
                  for file in target.rglob("*") if file.is_file()],
                str(launcher_target.relative_to(home)),
            ],
        }
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return manifest
    except Exception:
        # Roll back only directories created by this invocation.
        for path in reversed(created):
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink(missing_ok=True)
        raise


def _skill_version(path: Path) -> str | None:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("  skill_version:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install Algorithm Skill Bank Skills to a user-level Codex directory")
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1], help="Skill Bank checkout")
    parser.add_argument("--home", type=Path, default=Path.home(), help="Target user home (use an isolated directory for tests)")
    parser.add_argument("--cli-path", help="Optional absolute algokit executable path for ALGBANK_CLI resolution")
    parser.add_argument("--include-setup", action="store_true", help="Also install algbank-setup so it can be discovered outside this checkout")
    args = parser.parse_args(argv)
    try:
        manifest = install(args.source, args.home, args.cli_path, args.include_setup)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, "manifest": manifest}, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
