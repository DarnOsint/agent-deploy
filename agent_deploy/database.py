"""Database provisioner — SQLite setup and schema migrations."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent_deploy.deployer import Deployer


class DatabaseProvisioner(Deployer):
    """Provision and migrate a SQLite database.

    Parameters
    ----------
    db_path:
        Path to the SQLite database file.
    migrations_dir:
        Directory containing ``.sql`` migration files, applied in sorted order.
    """

    def __init__(
        self,
        db_path: str = "./data/app.db",
        migrations_dir: str | None = None,
        name: str = "database",
    ) -> None:
        super().__init__(name=name)
        self.db_path = Path(db_path)
        self.migrations_dir = Path(migrations_dir) if migrations_dir else None

    # -- public ---------------------------------------------------------------

    def deploy(self) -> dict[str, Any]:
        self._log("Provisioning database")

        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))

        # create internal migration tracking table
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS _migrations (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                filename  TEXT    NOT NULL UNIQUE,
                checksum  TEXT    NOT NULL,
                applied   TEXT    NOT NULL
            )
            """
        )
        conn.commit()

        applied = self._apply_migrations(conn)

        conn.close()

        state = {
            "status": "provisioned",
            "db_path": str(self.db_path.resolve()),
            "migrations_applied": applied,
        }
        self._save_state(state)
        self._log("Database provisioning complete")
        return state

    def status(self) -> dict[str, Any]:
        state = self._load_state()
        if state is None:
            return {"status": "not_provisioned"}
        return state

    def rollback(self) -> dict[str, Any]:
        history = self._load_history()
        if not history:
            self._log("No migration history to roll back to")
            return {"status": "no_history"}

        previous = history[-1]
        self._save_state(previous)
        self._log("Rolled back database state record (manual SQL rollback may be needed)")
        return previous

    # -- helpers --------------------------------------------------------------

    def _apply_migrations(self, conn: sqlite3.Connection) -> list[str]:
        """Apply all unapplied .sql files from migrations_dir in sorted order."""
        if self.migrations_dir is None or not self.migrations_dir.exists():
            self._log("No migrations directory configured or found")
            return []

        applied: list[str] = []
        existing = {
            row[0]
            for row in conn.execute("SELECT filename FROM _migrations").fetchall()
        }

        for sql_file in sorted(self.migrations_dir.glob("*.sql")):
            if sql_file.name in existing:
                continue

            self._log(f"Applying migration: {sql_file.name}")
            sql = sql_file.read_text()
            checksum = hashlib.sha256(sql.encode()).hexdigest()

            conn.executescript(sql)
            conn.execute(
                "INSERT INTO _migrations (filename, checksum, applied) VALUES (?, ?, ?)",
                (sql_file.name, checksum, datetime.now(timezone.utc).isoformat()),
            )
            conn.commit()
            applied.append(sql_file.name)

        return applied

    def execute(self, sql: str, params: tuple = ()) -> list[Any]:
        """Run an arbitrary SQL statement and return all rows."""
        conn = sqlite3.connect(str(self.db_path))
        try:
            cursor = conn.execute(sql, params)
            rows = cursor.fetchall()
            conn.commit()
            return rows
        finally:
            conn.close()
