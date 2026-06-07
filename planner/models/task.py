"""Task data model and TaskManager."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import IntEnum
from typing import Optional


class TaskType(IntEnum):
    SHORT = 0
    LONG = 1


class ProgressStage(IntEnum):
    EARLY = 0
    MIDDLE = 1
    LATE = 2


@dataclass
class Task:
    id: int
    name: str
    start_time: datetime
    deadline: datetime
    importance: int  # 1-5
    task_type: int = TaskType.SHORT  # 0=short, 1=long
    progress: int = ProgressStage.EARLY  # 0=early, 1=middle, 2=late
    done: bool = False

    def __post_init__(self):
        # Clamp importance
        self.importance = max(1, min(5, self.importance))

    def progress_str(self) -> str:
        if self.done:
            return "已完成"
        if self.task_type == TaskType.LONG:
            stages = {0: "前期", 1: "中期", 2: "后期"}
            return stages.get(self.progress, "未知")
        return "未完成"

    def type_str(self) -> str:
        return "长期" if self.task_type == TaskType.LONG else "短期"

    def is_overdue(self) -> bool:
        """Check if deadline has passed."""
        return self.deadline < datetime.now()

    def to_csv_row(self) -> str:
        """Serialize to CSV row matching C format."""
        return (
            f"{self.id},{self.name},"
            f"{self.start_time.strftime('%Y-%m-%d %H:%M')},"
            f"{self.deadline.strftime('%Y-%m-%d %H:%M')},"
            f"{self.importance},{self.task_type},{self.progress},"
            f"{1 if self.done else 0}"
        )


class TaskManager:
    """Manages a list of tasks in memory."""

    def __init__(self):
        self._tasks: list[Task] = []

    @property
    def tasks(self) -> list[Task]:
        return self._tasks

    def count(self) -> int:
        return len(self._tasks)

    def done_count(self) -> int:
        return sum(1 for t in self._tasks if t.done)

    def pending_count(self) -> int:
        return self.count() - self.done_count()

    def long_count(self) -> int:
        return sum(1 for t in self._tasks if t.task_type == TaskType.LONG)

    def next_id(self) -> int:
        """Get the next available task ID (max_id + 1)."""
        if not self._tasks:
            return 1
        return max(t.id for t in self._tasks) + 1

    def add_task(
        self,
        name: str,
        start_time: datetime,
        deadline: datetime,
        importance: int,
        task_type: int,
    ) -> Task:
        """Create and add a new task. Returns the created task."""
        task = Task(
            id=self.next_id(),
            name=name,
            start_time=start_time,
            deadline=deadline,
            importance=importance,
            task_type=task_type,
        )
        self._tasks.append(task)
        return task

    def find_by_id(self, task_id: int) -> Optional[Task]:
        """Find a task by its ID."""
        for t in self._tasks:
            if t.id == task_id:
                return t
        return None

    def advance_progress(self, task_id: int) -> bool:
        """Advance task progress. Short -> mark done. Long -> stage progression.
        Returns True on success, False if already done or not found."""
        t = self.find_by_id(task_id)
        if t is None:
            return False
        if t.done:
            return False

        if t.task_type == TaskType.SHORT:
            t.done = True
            return True

        # Long task: stage progression
        if t.progress == ProgressStage.EARLY:
            t.progress = ProgressStage.MIDDLE
            return True
        elif t.progress == ProgressStage.MIDDLE:
            t.progress = ProgressStage.LATE
            return True
        elif t.progress == ProgressStage.LATE:
            t.done = True
            return True
        return False

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID. Returns True on success."""
        for i, t in enumerate(self._tasks):
            if t.id == task_id:
                self._tasks.pop(i)
                return True
        return False

    def set_tasks(self, tasks: list[Task]):
        """Replace all tasks (used when loading from CSV)."""
        self._tasks = tasks
