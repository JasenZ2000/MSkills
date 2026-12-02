"""User-local configuration loading and validation (JSON, stdlib only)."""

from __future__ import annotations

import json
import os
import platform
from pathlib import Path
from typing import Any

CONFIG_ENV = "ALGBANK_CONFIG"


def default_config_path() -> Path:
    """Return the conventional per-user config location without creating it."""
    if os.name == "nt":
        base = os.environ.get("APPDATA")
        if base:
            return Path(base) / "AlgorithmSkillBank" / "config.json"
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg) / "algbank" / "config.json"
    return Path.home() / ".config" / "algbank" / "config.json"


def resolve_config_path(explicit: str | None = None) -> tuple[Path, str]:
    if explicit:
        return Path(explicit).expanduser(), "cli"
    env_path = os.environ.get(CONFIG_ENV)
    if env_path:
        return Path(env_path).expanduser(), "environment"
    return default_config_path(), "user-default"


def validate_config(path: Path) -> dict[str, Any]:
    """Load and validate the deliberately small v1 profile config."""
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError("Configuration file is missing") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON at line {exc.lineno}, column {exc.colno}") from exc
    except OSError as exc:
        raise ValueError(f"Cannot read configuration ({exc.__class__.__name__})") from exc

    if not isinstance(value, dict):
        raise ValueError("Top-level JSON value must be an object")
    if value.get("schema_version") != 1:
        raise ValueError("schema_version must be 1")
    profile = value.get("profile")
    if not isinstance(profile, dict):
        raise ValueError("profile must be an object")
    name = profile.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("profile.name must be a non-empty string")
    for key in ("data_roots", "model_roots"):
        if key in profile and (
            not isinstance(profile[key], list)
            or not all(isinstance(item, str) and item.strip() for item in profile[key])
        ):
            raise ValueError(f"profile.{key} must be an array of non-empty strings")
    if "output_root" in profile and profile["output_root"] is not None and not isinstance(profile["output_root"], str):
        raise ValueError("profile.output_root must be a string or null")
    return {"schema_version": 1, "profile_name": name.strip()}


def runtime_info() -> dict[str, str]:
    return {"python_version": platform.python_version(), "os": platform.system().lower()}
