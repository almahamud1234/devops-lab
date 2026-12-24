"""SQLite-backed remediation history and cooldown tracker."""

from pathlib import Path
import sqlite3
import time
from typing import Optional, Tuple


class RemediationStateStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path))

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS remediation_events ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "service TEXT NOT NULL, "
                "namespace TEXT NOT NULL, "
                "playbook TEXT NOT NULL, "
                "status TEXT NOT NULL, "
                "created_at REAL NOT NULL"
                ")"
            )
            conn.commit()

    def record_event(self, service: str, namespace: str, playbook: str, status: str, ts: Optional[float] = None) -> None:
        event_ts = ts if ts is not None else time.time()
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO remediation_events (service, namespace, playbook, status, created_at) VALUES (?, ?, ?, ?, ?)",
                (service, namespace, playbook, status, event_ts),
            )
            conn.commit()

    def get_service_window_stats(self, service: str, namespace: str, now_ts: Optional[float] = None) -> Tuple[int, Optional[float]]:
        current_ts = now_ts if now_ts is not None else time.time()
        one_hour_ago = current_ts - 3600.0
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*), MAX(created_at) FROM remediation_events "
                "WHERE service = ? AND namespace = ? AND created_at >= ?",
                (service, namespace, one_hour_ago),
            ).fetchone()
        count_1h = int(row[0] or 0) if row else 0
        last_ts = row[1] if row and row[1] is not None else None
        elapsed = max(0.0, current_ts - float(last_ts)) if last_ts is not None else None
        return count_1h, elapsed
