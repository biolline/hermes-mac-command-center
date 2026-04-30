from __future__ import annotations

import sqlite3
import time
from pathlib import Path
from typing import Any


class AuditStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts REAL NOT NULL,
                    action_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    actor TEXT,
                    detail TEXT
                )
                """
            )

    def record(self, action_id: str, status: str, actor: str | None = None, detail: str | None = None) -> dict[str, Any]:
        ts = time.time()
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO audit_log (ts, action_id, status, actor, detail) VALUES (?, ?, ?, ?, ?)",
                (ts, action_id, status, actor, detail),
            )
            item_id = cur.lastrowid
        return {"id": item_id, "ts": ts, "action_id": action_id, "status": status, "actor": actor, "detail": detail}

    def list(self, limit: int = 100) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, ts, action_id, status, actor, detail FROM audit_log ORDER BY id DESC LIMIT ?",
                (max(1, min(limit, 1000)),),
            ).fetchall()
        return [dict(row) for row in rows]
