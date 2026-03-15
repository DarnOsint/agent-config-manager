"""EnvOverride - Override configuration values from environment variables."""

from __future__ import annotations

import os
from typing import Any


class EnvOverride:
    """Read environment variables and convert them to config overrides.

    Variables follow the pattern ``PREFIX__SECTION__KEY=value`` where
    double-underscore (``__``) maps to nested dict levels.
    """

    def __init__(
        self,
        prefix: str = "AGENT",
        separator: str = "__",
    ) -> None:
        self._prefix = prefix
        self._separator = separator

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def prefix(self) -> str:
        """Return the configured prefix."""
        return self._prefix

    def from_env(self) -> dict[str, Any]:
        """Scan the environment and return a nested config dict."""
        prefix_sep = f"{self._prefix}{self._separator}"
        result: dict[str, Any] = {}

        for key, raw_value in os.environ.items():
            if not key.startswith(prefix_sep):
                continue
            parts = key[len(prefix_sep):].lower().split(self._separator.lower())
            value = self.type_cast(raw_value)
            current = result
            for part in parts[:-1]:
                current = current.setdefault(part, {})
            current[parts[-1]] = value

        return result

    @staticmethod
    def type_cast(value: str) -> Any:
        """Best-effort cast of a string to a Python native type.

        Supports booleans, ints, floats, and falls back to str.
        """
        lower = value.lower()
        if lower in ("true", "yes", "1", "on"):
            return True
        if lower in ("false", "no", "0", "off"):
            return False
        try:
            return int(value)
        except ValueError:
            pass
        try:
            return float(value)
        except ValueError:
            pass
        return value

    def list_overrides(self) -> dict[str, str]:
        """Return a flat dict of all matching env vars and their raw values."""
        prefix_sep = f"{self._prefix}{self._separator}"
        return {
            key: value
            for key, value in os.environ.items()
            if key.startswith(prefix_sep)
        }
