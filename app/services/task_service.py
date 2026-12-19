from app.models.task import Task


class TaskService:
    """In-memory task storage and the business rules around it."""

    def __init__(self) -> None:
        self.tasks: dict[int, Task] = {}
        self.next_id = 1

    @staticmethod
    def _validate_title(title: str) -> None:
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty.")

    @staticmethod
    def _validate_priority(priority: str) -> None:
        if priority not in Task.VALID_PRIORITIES:
            valid = ", ".join(Task.VALID_PRIORITIES)
            raise ValueError(
                f"Invalid priority {priority!r}. Expected one of: {valid}."
            )

    def create_task(
        self,
        title: str,
        description: str = "",
        priority: str = "medium",
    ) -> Task:
        self._validate_title(title)
        self._validate_priority(priority)

        task = Task(
            id=self.next_id,
            title=title,
            description=description,
            priority=priority,
        )

        self.tasks[task.id] = task
        self.next_id += 1

        return task

    def get_task(self, task_id: int) -> Task | None:
        return self.tasks.get(task_id)

    def get_all_tasks(self) -> list[Task]:
        return list(self.tasks.values())

    def update_task(
        self,
        task_id: int,
        title: str | None = None,
        description: str | None = None,
    ) -> Task | None:
        task = self.get_task(task_id)

        if task is None:
            return None

        if title is not None:
            self._validate_title(title)

        changed = False

        if title is not None and title != task.title:
            task.title = title
            changed = True

        if description is not None and description != task.description:
            task.description = description
            changed = True

        if changed:
            task.touch()

        return task

    def complete_task(self, task_id: int) -> Task | None:
        task = self.get_task(task_id)

        if task is None:
            return None

        task.mark_completed()

        return task

    def mark_pending(self, task_id: int) -> Task | None:
        task = self.get_task(task_id)

        if task is None:
            return None

        task.mark_pending()

        return task

    def get_completed_tasks(self) -> list[Task]:
        return [task for task in self.tasks.values() if task.completed]

    def get_pending_tasks(self) -> list[Task]:
        return [task for task in self.tasks.values() if not task.completed]

    def delete_task(self, task_id: int) -> bool:
        if task_id not in self.tasks:
            return False

        del self.tasks[task_id]

        return True
