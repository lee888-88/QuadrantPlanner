"""CSV storage module — fully compatible with the C original format.

CSV format: id,name,start_time,deadline,importance,task_type,progress,done
Time format: YYYY-MM-DD HH:MM
"""

import csv
import os
from datetime import datetime
from typing import List

import sys

# When frozen by PyInstaller, exe's directory is the base;
# otherwise use the project structure (planner/storage/ -> planner/ -> project root)
if getattr(sys, 'frozen', False):
    _PLANNER_DIR = os.path.dirname(sys.executable)
    _BASE_DIR = _PLANNER_DIR
else:
    _PLANNER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, _PLANNER_DIR)
    _BASE_DIR = os.path.dirname(_PLANNER_DIR)

from models.task import Task


# Default CSV path: tasks.csv next to the exe (frozen) or in project root (dev)
DEFAULT_CSV_PATH = os.path.join(_BASE_DIR, "tasks.csv")


def _parse_datetime(s: str) -> datetime:
    """Parse 'YYYY-MM-DD HH:MM' string to datetime."""
    return datetime.strptime(s.strip(), "%Y-%m-%d %H:%M")


def load_tasks(filepath: str = DEFAULT_CSV_PATH) -> List[Task]:
    """Load tasks from CSV file. Returns empty list if file doesn't exist."""
    tasks: List[Task] = []
    if not os.path.exists(filepath):
        return tasks

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row_num, row in enumerate(reader):
            if row_num == 0:
                # Skip header row: id,name,start_time,deadline,...
                continue
            if len(row) < 8:
                continue

            try:
                task = Task(
                    id=int(row[0].strip()),
                    name=row[1].strip(),
                    start_time=_parse_datetime(row[2]),
                    deadline=_parse_datetime(row[3]),
                    importance=int(row[4].strip()),
                    task_type=int(row[5].strip()),
                    progress=int(row[6].strip()),
                    done=(int(row[7].strip()) == 1),
                )
                tasks.append(task)
            except (ValueError, IndexError):
                continue

    return tasks


def save_tasks(tasks: List[Task], filepath: str = DEFAULT_CSV_PATH) -> bool:
    """Save tasks to CSV file. Returns True on success."""
    try:
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            f.write("id,name,start_time,deadline,importance,task_type,progress,done\n")
            for task in tasks:
                f.write(task.to_csv_row() + "\n")
        return True
    except OSError:
        return False
