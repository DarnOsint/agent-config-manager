"""SecretsManager - Secure handling of secrets with masking and rotation."""

from __future__ import annotations

import re
from copy import deepcopy
from typing import Any, Callable


class SecretsManager:
    """Manage secrets with masking, rotation, and safe retrieval."""

    def __init__(self) -> None:
        self._secrets: dict[str, str] = {}
        self._rotation_hooks: dict[str, Callable[[str, str], None]] = {}

    def get_secret(self, name: str) -> str | None:
        """Retrieve a secret by name. Returns None if not found."""
        return self._secrets.get(name)

    def set_secret(self, name: str, value: str) -> None:
        """Store a secret."""
        self._secrets[name] = value

    def rotate(
        self,
        name: str,
        new_value: str,
        callback: Callable[[str, str], None] | None = None,
    ) -> None:
        """Rotate a secret to a new value.

        Optionally invokes *callback(name, new_value)* after rotation so
        dependent services can be notified.
        """
        if name not in self._secrets:
            raise KeyError(f"Secret '{name}' does not exist; use set_secret first")
        self._secrets[name] = new_value
        if callback:
            callback(name, new_value)
        elif name in self._rotation_hooks:
            self._rotation_hooks[name](name, new_value)

    def register_rotation_hook(
        self, name: str, callback: Callable[[str, str], None]
    ) -> None:
        """Register a default rotation callback for a secret."""
        self._rotation_hooks[name] = callback

    def mask_in_logs(self, text: str, mask: str = "*******") -> str:
        """Replace all known secret values in *text* with *mask*.

        Longer secrets are replaced first to avoid partial matches.
        """
        result = text
        for value in sorted(self._secrets.values(), key=len, reverse=True):
            result = result.replace(value, mask)
        return result

    def list_secrets(self) -> list[str]:
        """Return the names of all stored secrets (values are never exposed)."""
        return list(self._secrets.keys())

    def delete_secret(self, name: str) -> None:
        """Remove a secret."""
        self._secrets.pop(name, None)
        self._rotation_hooks.pop(name, None)
