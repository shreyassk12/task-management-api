# Task Management API

A small in-memory task management service built with plain Python.

## Structure

```
app/
  models/task.py          # Task dataclass
  services/task_service.py # TaskService (create, get, update, complete, delete)
tests/
  test_task_service.py    # pytest suite
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run tests

```bash
pytest -v
```
