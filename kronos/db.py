# kronos/db.py
import sqlite3
import threading
from pathlib import Path
from typing import List, Dict, Optional

class KronosDB:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, db_path: str = "~/.kronos/kronos.db"):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init_db(db_path)
            return cls._instance

    def _init_db(self, db_path: str):
        """Initialize the database schema."""
        self.db_path = Path(db_path).expanduser()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.local = threading.local()

    def _get_conn(self) -> sqlite3.Connection:
        """Get a thread-local database connection."""
        if not hasattr(self.local, "conn"):
            self.local.conn = sqlite3.connect(self.db_path)
            self._init_schema()
        return self.local.conn

    def _init_schema(self):
        """Initialize the database schema for a new connection."""
        conn = self._get_conn()
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    command TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',  -- pending, running, completed, failed
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    started_at TIMESTAMP,
                    completed_at TIMESTAMP,
                    output TEXT,
                    error TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS dependencies (
                    task_id INTEGER NOT NULL,
                    depends_on INTEGER NOT NULL,
                    PRIMARY KEY (task_id, depends_on),
                    FOREIGN KEY (task_id) REFERENCES tasks(id),
                    FOREIGN KEY (depends_on) REFERENCES tasks(id)
                )
            """)

    def add_task(self, name: str, command: str) -> Optional[int]:
        """Add a new task to the database."""
        conn = self._get_conn()
        with conn:
            cursor = conn.execute(
                "INSERT INTO tasks (name, command) VALUES (?, ?)",
                (name, command)
            )
            return cursor.lastrowid

    def add_dependency(self, task_id: int, depends_on: int):
        """Add a dependency between tasks."""
        conn = self._get_conn()
        with conn:
            conn.execute(
                "INSERT INTO dependencies (task_id, depends_on) VALUES (?, ?)",
                (task_id, depends_on)
            )

    def get_pending_tasks(self) -> List[Dict]:
        """Get all pending tasks with no dependencies."""
        conn = self._get_conn()
        cursor = conn.execute(
            """
            SELECT t.id, t.name, t.command
            FROM tasks t
            LEFT JOIN dependencies d ON t.id = d.task_id
            WHERE t.status = 'pending' AND (d.depends_on IS NULL OR d.depends_on IN (
                SELECT id FROM tasks WHERE status = 'completed'
            ))
        """
        )
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def update_task_status(
        self, task_id: int, status: str, output: Optional[str] = None, error: Optional[str] = None
    ):
        """Update task status and output."""
        conn = self._get_conn()
        with conn:
            conn.execute(
                "UPDATE tasks SET status = ?, output = ?, error = ?, started_at = CASE WHEN ? = 'running' THEN CURRENT_TIMESTAMP ELSE started_at END, completed_at = CASE WHEN ? IN ('completed', 'failed') THEN CURRENT_TIMESTAMP ELSE completed_at END WHERE id = ?",
                (status, output, error, status, status, task_id)
            )

    def close(self):
        """Close the thread-local database connection."""
        if hasattr(self.local, "conn"):
            self.local.conn.close()
            del self.local.conn