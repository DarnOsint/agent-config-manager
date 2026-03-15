"""ConfigWatcher - Watch config files for changes and trigger hot-reload."""

from __future__ import annotations

import hashlib
import threading
import time
from pathlib import Path
from typing import Any, Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from agent_config.manager import ConfigManager


class ConfigWatcher:
    """Monitor a ConfigManager's source file and reload on change.

    Uses a lightweight polling approach so no OS-specific dependencies
    are required.
    """

    def __init__(
        self,
        manager: "ConfigManager",
        interval: float = 1.0,
    ) -> None:
        self._manager = manager
        self._interval = interval
        self._callbacks: list[Callable[[dict[str, Any]], None]] = []
        self._running = False
        self._thread: threading.Thread | None = None
        self._last_hash: str | None = None
        self._changes: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def watch(self) -> None:
        """Start watching for file changes in a background thread."""
        if self._running:
            return
        self._last_hash = self._file_hash()
        self._running = True
        self._thread = threading.Thread(target=self._poll, daemon=True)
        self._thread.start()

    def on_change(self, callback: Callable[[dict[str, Any]], None]) -> None:
        """Register a callback invoked with a change summary dict."""
        self._callbacks.append(callback)

    def stop(self) -> None:
        """Stop watching."""
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=self._interval * 2)
            self._thread = None

    def get_changes(self) -> list[dict[str, Any]]:
        """Return a list of recorded change events since last call, then clear."""
        changes = list(self._changes)
        self._changes.clear()
        return changes

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _file_hash(self) -> str | None:
        path = self._manager.source_path
        if path is None or not Path(path).exists():
            return None
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()

    def _poll(self) -> None:
        while self._running:
            time.sleep(self._interval)
            current_hash = self._file_hash()
            if current_hash != self._last_hash:
                self._last_hash = current_hash
                old_data = dict(self._manager.data)
                self._manager.reload()
                change_record = {
                    "timestamp": time.time(),
                    "old": old_data,
                    "new": dict(self._manager.data),
                }
                self._changes.append(change_record)
                for cb in self._callbacks:
                    try:
                        cb(change_record)
                    except Exception:
                        pass  # Don't crash the watcher on callback errors
