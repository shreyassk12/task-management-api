from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import ClassVar


def utc_now() -> datetime:
    """Return the current time as a timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


@dataclass
class Task:
    """A single task held in memory by TaskService."""

    VALID_PRIORITIES: ClassVar[tuple[str, ...]] = ("low", "medium", "high")

    id: int
    title: str
    description: str = ""
    priority: str = "medium"
    completed: bool = False
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)

    def touch(self) -> None:
        """Record that the task changed by refreshing updated_at."""
        self.updated_at = utc_now()

    def mark_completed(self) -> None:
        """Mark the task completed, refreshing updated_at if it changed."""
        if not self.completed:
            self.completed = True
            self.touch()

    def mark_pending(self) -> None:
        """Mark the task pending, refreshing updated_at if it changed."""
        if self.completed:
            self.completed = False
            self.touch()
