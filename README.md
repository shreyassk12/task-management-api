# Task Management API

A small in-memory task management service built with plain Python. It is
intentionally lightweight: no web framework, no database, just dataclasses and
a service class, which makes it a good place to practise backend fundamentals.

## Project structure

```
task-management-api/
├── app/
│   ├── models/
│   │   └── task.py            # Task dataclass (the domain entity)
│   └── services/
│       └── task_service.py    # TaskService (business rules + in-memory storage)
├── tests/
│   └── test_task_service.py   # pytest suite for TaskService behaviour
├── pytest.ini                 # pytest configuration (pythonpath, testpaths)
├── requirements.txt           # development dependencies
├── .gitignore
└── README.md
```

## The Task model

`app/models/task.py` defines the `Task` dataclass, which represents one task:

| Field         | Type       | Default            | Meaning                                  |
| ------------- | ---------- | ------------------ | ---------------------------------------- |
| `id`          | `int`      | required           | Unique identifier assigned by the service |
| `title`       | `str`      | required           | Short name of the task                   |
| `description` | `str`      | `""`               | Optional details                        |
| `priority`    | `str`      | `"medium"`         | One of `low`, `medium`, `high`            |
| `completed`   | `bool`     | `False`            | Whether the task is done                 |
| `created_at`  | `datetime` | now (UTC)          | When the task was created                |
| `updated_at`  | `datetime` | now (UTC)          | When the task last changed               |

Responsibilities of the model:

- Holding the task's data.
- Knowing the valid priorities (`Task.VALID_PRIORITIES`).
- Changing its own state safely: `mark_completed()` and `mark_pending()`.
- Maintaining timestamps: `updated_at` is refreshed only when the state
  actually changes (`touch()`).

Both timestamps are timezone-aware UTC datetimes, created with
`dataclasses.field(default_factory=...)` so every task gets its own value
instead of sharing one mutable default.

## The TaskService

`app/services/task_service.py` owns the business rules and the in-memory
storage (`dict[int, Task]`). It is the layer you would later put an API on top
of.

Responsibilities:

- Assigning ids and storing tasks.
- Validating input (non-empty titles, valid priorities).
- Looking tasks up and returning `None` when one does not exist.
- Updating tasks and refreshing `updated_at` only on real changes.
- Filtering tasks by status.
- Deleting tasks.

## Supported operations

| Method                          | Returns          | Behaviour                                       |
| ------------------------------- | ---------------- | ----------------------------------------------- |
| `create_task(title, description="", priority="medium")` | `Task` | Creates and stores a task |
| `get_task(task_id)`             | `Task \| None`   | One task, or `None`                             |
| `get_all_tasks()`               | `list[Task]`     | Every stored task                               |
| `update_task(task_id, title=None, description=None)` | `Task \| None` | Updates only the fields you pass |
| `complete_task(task_id)`        | `Task \| None`   | Marks a task completed                          |
| `mark_pending(task_id)`         | `Task \| None`   | Reopens a completed task                        |
| `get_completed_tasks()`         | `list[Task]`     | Only completed tasks                            |
| `get_pending_tasks()`           | `list[Task]`     | Only pending tasks                              |
| `delete_task(task_id)`          | `bool`           | `True` if deleted, `False` if it did not exist   |

Invalid input (blank title, unknown priority) raises `ValueError`.

## Setup

Requires Python 3.10+ (the code uses `X | None` type syntax).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the tests

```bash
pytest -v
```

`pytest.ini` adds the project root to `pythonpath`, so `app` can be imported
without installing the project as a package.

## Example

```python
from app.services.task_service import TaskService

service = TaskService()
task = service.create_task("Write README", priority="high")
service.complete_task(task.id)

print(task.completed)   # True
print(task.priority)    # high
```

## Current limitations

- Data lives in memory and disappears when the process exits.
- Ids are never reused after deletion.
- No persistence, HTTP API, authentication, or concurrency handling yet.

These are deliberate: the project grows one layer at a time as part of a
backend learning roadmap.
