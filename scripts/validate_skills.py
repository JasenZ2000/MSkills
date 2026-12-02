"""Minimal static checks for Codex-discoverable Skill files."""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def validate_skill(path: Path, check_directory_name: bool = True) -> list[str]:
    errors: list[str] = []
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError as exc:
        return [f"{path}: cannot read ({exc.__class__.__name__})"]
    if not lines or lines[0].strip() != "---":
        return [f"{path}: missing YAML frontmatter opener"]
    try:
        end = next(i for i, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration:
        return [f"{path}: missing YAML frontmatter closer"]
    frontmatter = lines[1:end]
    names = [line.split(":", 1)[1].strip() for line in frontmatter if line.startswith("name:")]
    descriptions = [line.split(":", 1)[1].strip() for line in frontmatter if line.startswith("description:")]
    if len(names) != 1 or not names[0]:
        errors.append(f"{path}: frontmatter must contain one non-empty name")
    elif not NAME_RE.fullmatch(names[0]):
        errors.append(f"{path}: name must be lowercase kebab-case")
    elif check_directory_name and names[0] != path.parent.name:
        errors.append(f"{path}: name '{names[0]}' must match directory '{path.parent.name}'")
    if len(descriptions) != 1 or not descriptions[0]:
        errors.append(f"{path}: frontmatter must contain one non-empty single-line description")
    if not any(line.strip() for line in lines[end + 1 :]):
        errors.append(f"{path}: Skill body is empty")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-dir", type=Path, default=Path(__file__).resolve().parents[1] / ".agents" / "skills", help="Directory containing direct-child skill folders")
    parser.add_argument("--template", type=Path, default=Path(__file__).resolve().parents[1] / "templates" / "skill" / "SKILL.md", help="Template Skill file to validate")
    args = parser.parse_args(argv)
    root = args.skills_dir.expanduser().resolve()
    files = sorted(root.glob("*/SKILL.md")) if root.is_dir() else []
    if not files:
        print(f"ERROR: no skill folders with SKILL.md under {root}", file=sys.stderr)
        return 1
    errors = [error for path in files for error in validate_skill(path)]
    template = args.template.expanduser().resolve()
    errors.extend(validate_skill(template, check_directory_name=False))
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"OK: validated {len(files)} Skill file(s) and template {template}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
