"""Create an isolated virtual environment and install this checkout into it."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--venv", required=True, help="New environment path; it must not already exist")
    parser.add_argument("--video", action="store_true", help="Also install the optional OpenCV video runtime into this new venv")
    args = parser.parse_args()
    target = Path(args.venv).expanduser().resolve()
    protected = [ROOT.resolve(), Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()]
    conda = os.environ.get("CONDA_PREFIX")
    if conda:
        protected.append(Path(conda).expanduser().resolve())
    if any(target == item or item in target.parents for item in protected):
        parser.error("Choose a new environment path outside this repository and all existing Python environments")
    if target.exists():
        parser.error(f"Refusing to reuse or overwrite existing path: {target}")

    target.parent.mkdir(parents=True, exist_ok=True)
    venv.EnvBuilder(with_pip=True).create(target)
    python = target / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    requirement = f"{ROOT}[video]" if args.video else str(ROOT)
    command = [str(python), "-m", "pip", "install"]
    if not args.video:
        command.append("--no-deps")
    command.append(requirement)
    result = subprocess.run(command, check=False)
    if result.returncode:
        print("Install failed. The newly created environment was left intact for inspection.", file=sys.stderr)
        return result.returncode
    executable = target / ("Scripts/algokit.exe" if os.name == "nt" else "bin/algokit")
    print(f"Installed algorithm-tools into isolated environment: {target}")
    print(f"CLI: {executable}")
    print("No global PATH, Conda environment, or user configuration was changed.")
    if args.video:
        print("Optional video extra installed in this venv.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

