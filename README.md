# Kronos: Local-First AI Agent Task Scheduler

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Kronos** is a **local-first task scheduler** for AI agents (Hermes, Claude Code, Codex, Cursor). It enables agents to **self-orchestrate** long-running workflows with **dependencies**, **persistence**, and **offline support**.

## Why Kronos?
AI agents today **lack persistent task scheduling**. Users must:
- Manually re-run failed tasks.
- Manually chain dependent tasks (e.g., "After tests pass, deploy").
- Manually monitor long-running jobs.

Kronos solves this by:
1. **Storing tasks** in a local SQLite database (persistent across sessions).
2. **Supporting dependencies** (e.g., `kronos schedule "Deploy" --after 1`).
3. **Integrating with AI agents** via CLI/API.
4. **Working offline** (no cloud dependency).

## Installation
```bash
pip install kronos-scheduler
```

## Usage
### CLI
```bash
# Initialize the database
kronos init

# Schedule a task
kronos schedule "Run tests" "pytest"

# Schedule a dependent task
kronos schedule "Deploy" "ansible-playbook deploy.yml" --after 1

# Run all pending tasks
kronos run
```

### API
```python
from kronos.api import app
import uvicorn

uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Technical Architecture
- **Database**: SQLite (thread-safe, local-first).
- **Scheduler**: Thread-based task execution.
- **CLI**: Click-based interface.
- **API**: FastAPI for AI agent integration.

## License
MIT © Femirins