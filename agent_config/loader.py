"""ConfigLoader - Load configuration from multiple sources."""

from __future__ import annotations

import json
import os
from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge override into base, returning a new dict."""
    result = deepcopy(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result


class ConfigLoader:
    """Load configuration data from YAML, JSON, environment variables, or dicts."""

    @staticmethod
    def from_yaml(path: str | Path) -> dict[str, Any]:
        """Load configuration from a YAML file."""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        return data if isinstance(data, dict) else {}

    @staticmethod
    def from_json(path: str | Path) -> dict[str, Any]:
        """Load configuration from a JSON file."""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        with open(path, "r") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("JSON config must be a mapping at the top level")
        return data

    @staticmethod
    def from_env(prefix: str = "AGENT", separator: str = "__") -> dict[str, Any]:
        """Load configuration from environment variables.

        Variables are expected in the form PREFIX__SECTION__KEY=value.
        Double-underscore separators map to nested dict keys.
        """
        prefix_with_sep = f"{prefix}{separator}"
        result: dict[str, Any] = {}
        for key, value in os.environ.items():
            if not key.startswith(prefix_with_sep):
                continue
            parts = key[len(prefix_with_sep):].lower().split(separator.lower())
            current = result
            for part in parts[:-1]:
                current = current.setdefault(part, {})
            current[parts[-1]] = value
        return result

    @staticmethod
    def from_dict(data: dict[str, Any]) -> dict[str, Any]:
        """Load configuration from a Python dict (deep-copied)."""
        return deepcopy(data)

    @staticmethod
    def merge_sources(*sources: dict[str, Any]) -> dict[str, Any]:
        """Deep-merge multiple config dicts. Later sources take priority."""
        if not sources:
            return {}
        result = deepcopy(sources[0])
        for source in sources[1:]:
            result = _deep_merge(result, source)
        return result
