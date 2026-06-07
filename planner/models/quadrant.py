"""Quadrant classification logic — mirrors quadrant.c exactly."""

from datetime import datetime
from enum import IntEnum

from .task import Task

# URGENCY_THRESHOLD = 3 days = 259200 seconds
URGENCY_THRESHOLD_SECONDS = 3 * 86400


class Quadrant(IntEnum):
    Q1 = 0  # Important & Urgent
    Q2 = 1  # Important & Not Urgent
    Q3 = 2  # Not Important & Urgent
    Q4 = 3  # Not Important & Not Urgent


QUADRANT_NAMES = {
    Quadrant.Q1: "Q1 - 重要且紧急",
    Quadrant.Q2: "Q2 - 重要不紧急",
    Quadrant.Q3: "Q3 - 不重要紧急",
    Quadrant.Q4: "Q4 - 不重要不紧急",
}

QUADRANT_ADVICE = {
    Quadrant.Q1: "立即去做",
    Quadrant.Q2: "计划安排",
    Quadrant.Q3: "快速处理",
    Quadrant.Q4: "减少/暂缓",
}


def should_show(task: Task) -> bool:
    """Check if task should appear in the quadrant view.
    Mirrors quadrant_should_show():
    - Not done
    - start_time <= now
    """
    if task.done:
        return False
    now = datetime.now()
    if task.start_time > now:
        return False
    return True


def classify(task: Task) -> Quadrant:
    """Classify a task into one of four quadrants.
    Mirrors quadrant_classify():
    - important = importance >= 3
    - urgent = (deadline - now) <= 3 days OR already overdue
    """
    is_important = task.importance >= 3
    now = datetime.now()
    remaining = (task.deadline - now).total_seconds()

    if remaining < 0:
        is_urgent = True
    elif remaining <= URGENCY_THRESHOLD_SECONDS:
        is_urgent = True
    else:
        is_urgent = False

    if is_important and is_urgent:
        return Quadrant.Q1
    if is_important and not is_urgent:
        return Quadrant.Q2
    if not is_important and is_urgent:
        return Quadrant.Q3
    return Quadrant.Q4
