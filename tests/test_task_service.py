from datetime import timezone

import pytest

from app.services.task_service import TaskService


@pytest.fixture
def service() -> TaskService:
    return TaskService()


# --- create_task -----------------------------------------------------------


def test_create_task(service):
    task = service.create_task("Learn Python", "Backend development")

    assert task.id == 1
    assert task.title == "Learn Python"
    assert task.description == "Backend development"
    assert task.completed is False
    assert service.get_task(task.id) is task


def test_create_task_defaults_to_medium_priority(service):
    task = service.create_task("Default priority")

    assert task.priority == "medium"


@pytest.mark.parametrize("priority", ["low", "high"])
def test_create_task_with_custom_priority(service, priority):
    task = service.create_task("Priority task", priority=priority)

    assert task.priority == priority


def test_create_task_rejects_invalid_priority(service):
    with pytest.raises(ValueError, match="priority"):
        service.create_task("Task", priority="urgent")

    assert service.get_all_tasks() == []


def test_create_task_rejects_empty_title(service):
    with pytest.raises(ValueError, match="title"):
        service.create_task("")

    assert service.get_all_tasks() == []


def test_create_task_rejects_whitespace_only_title(service):
    with pytest.raises(ValueError, match="title"):
        service.create_task("   \t\n")

    assert service.get_all_tasks() == []


def test_create_task_creates_timezone_aware_utc_timestamps(service):
    task = service.create_task("Timestamps")

    assert task.created_at.tzinfo == timezone.utc
    assert task.updated_at.tzinfo == timezone.utc


# --- reads -----------------------------------------------------------------


def test_get_task(service):
    created = service.create_task("Learn FastAPI")

    assert service.get_task(created.id) is created


def test_get_task_returns_none_for_missing_id(service):
    assert service.get_task(999) is None


def test_get_all_tasks(service):
    first = service.create_task("First")
    second = service.create_task("Second")

    assert service.get_all_tasks() == [first, second]
    assert second.id == first.id + 1


# --- update_task -----------------------------------------------------------


def test_update_task_title(service):
    task = service.create_task("Old title", "Keep this description")

    updated = service.update_task(task.id, title="New title")

    assert updated is task
    assert task.title == "New title"
    assert task.description == "Keep this description"


def test_update_task_description(service):
    task = service.create_task("Keep this title", "Old description")

    updated = service.update_task(task.id, description="New description")

    assert updated is task
    assert task.title == "Keep this title"
    assert task.description == "New description"


def test_update_task_returns_none_for_missing_id(service):
    assert service.update_task(999, title="New title") is None


@pytest.mark.parametrize("title", ["", "   "])
def test_update_task_rejects_empty_title(service, title):
    task = service.create_task("Original title")

    with pytest.raises(ValueError, match="title"):
        service.update_task(task.id, title=title)

    assert task.title == "Original title"


def test_update_task_changes_updated_at(service):
    task = service.create_task("Original")
    created_at = task.created_at
    previous_updated_at = task.updated_at

    service.update_task(task.id, title="Changed")

    assert task.updated_at > previous_updated_at
    assert task.created_at == created_at


def test_update_task_does_not_change_updated_at_when_nothing_changes(service):
    task = service.create_task("Same title", "Same description")
    previous_updated_at = task.updated_at

    service.update_task(task.id)
    service.update_task(
        task.id,
        title="Same title",
        description="Same description",
    )

    assert task.updated_at == previous_updated_at


# --- status changes --------------------------------------------------------


def test_complete_task(service):
    task = service.create_task("Write tests")

    completed = service.complete_task(task.id)

    assert completed is task
    assert task.completed is True


def test_complete_task_changes_updated_at(service):
    task = service.create_task("Write tests")
    previous_updated_at = task.updated_at

    service.complete_task(task.id)

    assert task.updated_at > previous_updated_at


def test_complete_task_returns_none_for_missing_id(service):
    assert service.complete_task(999) is None


def test_mark_pending(service):
    task = service.create_task("Reopen me")
    service.complete_task(task.id)

    pending = service.mark_pending(task.id)

    assert pending is task
    assert task.completed is False


def test_mark_pending_changes_updated_at(service):
    task = service.create_task("Reopen me")
    service.complete_task(task.id)
    previous_updated_at = task.updated_at

    service.mark_pending(task.id)

    assert task.updated_at > previous_updated_at


def test_mark_pending_returns_none_for_missing_id(service):
    assert service.mark_pending(999) is None


# --- filtering -------------------------------------------------------------


def test_get_completed_tasks(service):
    done = service.create_task("Done")
    service.create_task("Still pending")
    also_done = service.create_task("Also done")

    service.complete_task(done.id)
    service.complete_task(also_done.id)

    completed = service.get_completed_tasks()

    assert {task.id for task in completed} == {done.id, also_done.id}
    assert all(task.completed for task in completed)


def test_get_completed_tasks_returns_empty_list_when_none_are_completed(service):
    service.create_task("Not done yet")

    assert service.get_completed_tasks() == []


def test_get_pending_tasks(service):
    pending = service.create_task("Pending")
    done = service.create_task("Done")
    service.complete_task(done.id)

    result = service.get_pending_tasks()

    assert result == [pending]
    assert result[0].completed is False


def test_get_pending_tasks_returns_empty_list_after_completing_all(service):
    task = service.create_task("Done")
    service.complete_task(task.id)

    assert service.get_pending_tasks() == []


# --- deletion --------------------------------------------------------------


def test_delete_task(service):
    task = service.create_task("Delete me")

    assert service.delete_task(task.id) is True
    assert service.get_task(task.id) is None


def test_delete_nonexistent_task(service):
    assert service.delete_task(999) is False
