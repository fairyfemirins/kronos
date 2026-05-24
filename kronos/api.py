# kronos/api.py
from fastapi import FastAPI, HTTPException
from .db import KronosDB
from .scheduler import KronosScheduler

app = FastAPI(title="Kronos API")

db = KronosDB()
scheduler = KronosScheduler(db)

@app.post("/tasks")
def create_task(name: str, command: str, depends_on: int | None = None):
    """Create a new task."""
    task_id = db.add_task(name, command)
    if depends_on is not None and task_id:
        db.add_dependency(task_id, depends_on)
    return {"task_id": task_id}

@app.post("/tasks/run")
def run_tasks():
    """Run all pending tasks."""
    scheduler.run_pending_tasks()
    return {"status": "running"}

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    """Get task status."""
    cursor = db.conn.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    )
    task = cursor.fetchone()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return dict(task)