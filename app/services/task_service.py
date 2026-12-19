
from app.models.task import Task


class TaskService:

    def __init__(self):
        self.tasks: dict[int, Task] = {}
        self.next_id = 1

    def create_task(
        self,
        title: str,
        description: str = ""
    ) -> Task:

        task = Task(
            id=self.next_id,
            title=title,
            description=description
        )

        self.tasks[self.next_id] = task
        self.next_id += 1

        return task

    def get_task(self, task_id: int) -> Task | None:
        return self.tasks.get(task_id)

    def get_all_tasks(self) -> list[Task]:
        return list(self.tasks.values())

    def complete_task(self, task_id: int) -> Task | None:

        task = self.get_task(task_id)

        if task is None:
            return None

        task.mark_completed()

        return task

    def delete_task(self, task_id: int) -> bool:

        if task_id not in self.tasks:
            return False

        del self.tasks[task_id]

        return True

    def update_task(
        self,
        task_id: int,
        title: str | None = None,
        description: str | None = None
         ) -> Task | None:

        task = self.get_task(task_id)

        if task is None:
            return None

        if title is not None:
            task.title = title

        if description is not None:
            task.description = description

        return task

    def get_completed_tasks(self) -> list[Task]:
        return [task for task in self.tasks.values() if task.completed]

    def get_pending_tasks(self) -> list[Task]:
        pending = []

        for task in self.tasks.values():
            if not task.completed:
                pending.append(task)

        return pending