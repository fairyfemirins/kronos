# kronos/cli.py
import click
from .db import KronosDB
from .scheduler import KronosScheduler

@click.group()
def cli():
    """Kronos: Local-First AI Agent Task Scheduler"""
    pass

@cli.command()
def init():
    """Initialize the Kronos database."""
    db = KronosDB()
    db.close()
    click.echo("✅ Kronos database initialized.")

from typing import Optional

@cli.command()
@click.argument("name")
@click.argument("command")
@click.option("--after", "depends_on", type=int, help="Task ID to depend on")
def schedule(name: str, command: str, depends_on: Optional[int] = None):
    """Schedule a new task."""
    db = KronosDB()
    task_id = db.add_task(name, command)
    if depends_on and task_id:
        db.add_dependency(task_id, depends_on)
    db.close()
    if task_id:
        click.echo(f"✅ Task '{name}' scheduled with ID: {task_id}")
    else:
        click.echo("❌ Failed to schedule task.")

@cli.command()
def run():
    """Run all pending tasks."""
    scheduler = KronosScheduler()
    scheduler.run_pending_tasks()
    click.echo("✅ Running pending tasks...")

if __name__ == "__main__":
    cli()