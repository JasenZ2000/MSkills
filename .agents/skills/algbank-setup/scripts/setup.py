from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def _manifest_paths() -> list[Path]:
    paths = [Path.home() / ".config" / "algbank" / "installation-manifest.json"]
    if os.name == "nt":
        appdata = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        paths.insert(0, appdata / "AlgorithmSkillBank" / "installation-manifest.json")
    else:
        config = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        paths.insert(0, config / "algbank" / "installation-manifest.json")
    return paths


def _source_from_records() -> Path | None:
    paths = []
    if os.name == "nt":
        local = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        paths.append(local / "AlgorithmSkillBank" / "runtime.json")
    else:
        config = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        paths.append(config / "algbank" / "runtime.json")
    paths.extend(_manifest_paths())
    for path in paths:
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        source = value.get("source_root")
        if not source:
            source = value.get("runtime", {}).get("source_root")
        if isinstance(source, str):
            root = Path(source).expanduser()
            if (root / "scripts" / "setup_runtime.py").is_file():
                return root
    return None


def main() -> int:
    script = Path(__file__).resolve()
    roots = list(script.parents)
    source_root = next((path for path in roots
                        if (path / "scripts" / "setup_runtime.py").is_file()
                        and (path / "pyproject.toml").is_file()), None)
    source_root = source_root or _source_from_records()
    if source_root is None:
        print("algbank-setup: cannot locate the Skill Bank checkout; open its checkout or reinstall the user-level Skills from it.",
              file=sys.stderr)
        return 2
    helper = source_root / "scripts" / "setup_runtime.py"
    result = subprocess.run([sys.executable, str(helper), *sys.argv[1:]], check=False)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
