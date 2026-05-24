# kronos/scheduler.py
import subprocess
import threading
from typing import Optional
from .db import KronosDB

class KronosScheduler:
    def __init__(self):
        self.db = None
        self.lock = threading.Lock()

    def _get_db(self) -> KronosDB:
        """Get a thread-local database connection."""
        if not self.db:
            self.db = KronosDB()
        return self.db

    def run_task(self, task_id: int, name: str, command: str):
        """Run a task in a background thread."""
        db = self._get_db()
        db.update_task_status(task_id, "running")
        try:
            result = subprocess.run(
                command, shell=True, check=True, capture_output=True, text=True
            )
            db.update_task_status(
                task_id, "completed", output=result.stdout, error=result.stderr
            )
        except subprocess.CalledProcessError as e:
            db.update_task_status(
                task_id, "failed", output=e.stdout, error=e.stderr
            )

    def run_pending_tasks(self):
        """Run all pending tasks with no dependencies."""
        db = self._get_db()
        tasks = db.get_pending_tasks()
        for task in tasks:
            thread = threading.Thread(
                target=self.run_task, args=(task["id"], task["name"], task["command"])
            )
            thread.start()