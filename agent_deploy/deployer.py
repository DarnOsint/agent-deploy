"""Base deployer with the interface every deployment target must implement."""

from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


STATE_DIR = Path.home() / ".deploy_state"


class Deployer(ABC):
    """Abstract base class for all deployers.

    Every concrete deployer must implement deploy(), status(), rollback(),
    and logs().  The base class provides state-persistence helpers so that
    deployments can be tracked, inspected, and rolled back.
    """

    def __init__(self, name: str = "default") -> None:
        self.name = name
        self._state_dir = STATE_DIR / name
        self._state_dir.mkdir(parents=True, exist_ok=True)
        self._log_lines: list[str] = []

    # -- public interface -----------------------------------------------------

    @abstractmethod
    def deploy(self) -> dict[str, Any]:
        """Execute the deployment and return a result dict."""

    @abstractmethod
    def status(self) -> dict[str, Any]:
        """Return the current deployment status."""

    @abstractmethod
    def rollback(self) -> dict[str, Any]:
        """Roll back to the previous deployment state."""

    def logs(self, tail: int = 50) -> list[str]:
        """Return the most recent *tail* log lines."""
        return self._log_lines[-tail:]

    # -- helpers --------------------------------------------------------------

    def _log(self, message: str) -> None:
        ts = datetime.now(timezone.utc).isoformat()
        line = f"[{ts}] {message}"
        self._log_lines.append(line)

    def _save_state(self, state: dict[str, Any]) -> Path:
        """Persist deployment state to disk as JSON."""
        state_file = self._state_dir / "state.json"
        history_file = self._state_dir / "history.json"

        # append current state to history before overwriting
        history: list[dict[str, Any]] = []
        if history_file.exists():
            history = json.loads(history_file.read_text())
        if state_file.exists():
            history.append(json.loads(state_file.read_text()))
            history_file.write_text(json.dumps(history, indent=2))

        state["timestamp"] = datetime.now(timezone.utc).isoformat()
        state_file.write_text(json.dumps(state, indent=2))
        return state_file

    def _load_state(self) -> dict[str, Any] | None:
        state_file = self._state_dir / "state.json"
        if state_file.exists():
            return json.loads(state_file.read_text())
        return None

    def _load_history(self) -> list[dict[str, Any]]:
        history_file = self._state_dir / "history.json"
        if history_file.exists():
            return json.loads(history_file.read_text())
        return []
