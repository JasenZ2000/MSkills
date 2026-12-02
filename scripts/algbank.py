#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def main() -> int:
    override = os.environ.get("ALGBANK_CLI")
    if override:
        executable = Path(override).expanduser()
    else:
        config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        runtime_path = config_home / "algbank" / "runtime.json"
        manifest_path = config_home / "algbank" / "installation-manifest.json"
        configured = None
        try:
            runtime = json.loads(runtime_path.read_text(encoding="utf-8"))
            configured = runtime["runtime"]["cli_path"]
        except FileNotFoundError:
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                configured = manifest["runtime"]["cli_path"]
            except (OSError, ValueError, KeyError, TypeError) as exc:
                print(f"algbank launcher: cannot read configured Runtime from {runtime_path} or {manifest_path}", file=sys.stderr)
                return 2
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(f"algbank launcher: invalid Runtime record at {runtime_path}", file=sys.stderr)
            return 2
        if not configured:
            print("algbank launcher: no algokit CLI recorded; reinstall with --cli-path", file=sys.stderr)
            return 2
        executable = Path(configured).expanduser()

    if not executable.is_file():
        print(f"algbank launcher: configured CLI does not exist: {executable}", file=sys.stderr)
        return 2
    os.execv(str(executable), [str(executable), *sys.argv[1:]])
    return 127


if __name__ == "__main__":
    raise SystemExit(main())
