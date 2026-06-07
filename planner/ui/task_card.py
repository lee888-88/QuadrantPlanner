"""Task card widget displayed inside quadrant panels.

Supports:
- Visual display of task info (name, deadline, importance stars, type badge, progress)
- Double-click -> edit dialog
- Overdue tasks get red left border highlight
"""

from datetime import datetime

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QGraphicsDropShadowEffect,
)

from models.task import Task, TaskType


class TaskCard(QFrame):
    """A single task card widget."""

    double_clicked = pyqtSignal(int)  # task_id

    # Quadrant accent colors (left border strip)
    ACCENT_COLORS = {
        0: "#E74C3C",  # Q1 - Red
        1: "#F39C12",  # Q2 - Amber
        2: "#3498DB",  # Q3 - Blue
        3: "#7F8C8D",  # Q4 - Grey
    }

    def __init__(self, task: Task, quadrant: int, parent=None):
        super().__init__(parent)
        self._task = task
        self._quadrant = quadrant
        self._accent = self.ACCENT_COLORS.get(quadrant, "#7F8C8D")
        self._init_ui()
        self._apply_styles()

    def _init_ui(self):
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(90)
        self.setMinimumWidth(200)

        # Main layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(8, 6, 8, 6)
        main_layout.setSpacing(8)

        # Left accent strip
        self._accent_bar = QFrame()
        self._accent_bar.setFixedWidth(4)
        self._accent_bar.setStyleSheet(
            f"background-color: {self._accent}; border-radius: 2px;"
        )
        main_layout.addWidget(self._accent_bar)

        # Content area
        content = QVBoxLayout()
        content.setSpacing(3)

        # Row 1: name + type badge
        row1 = QHBoxLayout()
        row1.setSpacing(6)

        self._name_label = QLabel(self._task.name)
        self._name_label.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        self._name_label.setStyleSheet("color: #2C3E50;")
        self._name_label.setWordWrap(True)
        row1.addWidget(self._name_label, 1)

        # Type badge
        type_text = self._task.type_str()
        type_bg = "#F39C12" if self._task.task_type == TaskType.LONG else "#3498DB"
        self._type_badge = QLabel(type_text)
        self._type_badge.setFixedWidth(32)
        self._type_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._type_badge.setStyleSheet(
            f"background-color: {type_bg}; color: white; "
            f"border-radius: 8px; padding: 1px 4px; font-size: 10px;"
        )
        row1.addWidget(self._type_badge)
        content.addLayout(row1)

        # Row 2: deadline
        row2 = QHBoxLayout()
        row2.setSpacing(4)
        deadline_icon = QLabel("📅")
        deadline_icon.setStyleSheet("font-size: 11px;")
        row2.addWidget(deadline_icon)

        deadline_str = self._task.deadline.strftime("%m-%d %H:%M")
        self._deadline_label = QLabel(f"截止: {deadline_str}")
        self._deadline_label.setStyleSheet("color: #7F8C8D; font-size: 11px;")
        row2.addWidget(self._deadline_label)
        row2.addStretch()
        content.addLayout(row2)

        # Row 3: importance stars + progress
        row3 = QHBoxLayout()
        row3.setSpacing(6)

        stars = "★" * self._task.importance + "☆" * (5 - self._task.importance)
        self._stars_label = QLabel(stars)
        self._stars_label.setStyleSheet("color: #F1C40F; font-size: 12px;")
        row3.addWidget(self._stars_label)

        row3.addStretch()

        progress_text = self._task.progress_str()
        if self._task.is_overdue():
            progress_text = "⚠ 已超时"
            self._progress_label = QLabel(progress_text)
            self._progress_label.setStyleSheet(
                "color: #E74C3C; font-size: 11px; font-weight: bold;"
            )
        else:
            self._progress_label = QLabel(progress_text)
            self._progress_label.setStyleSheet("color: #95A5A6; font-size: 11px;")

        row3.addWidget(self._progress_label)
        content.addLayout(row3)

        main_layout.addLayout(content, 1)

    def _apply_styles(self):
        # Check overdue for special styling
        is_overdue = self._task.is_overdue()
        border_color = "#E74C3C" if is_overdue else "#E0E0E0"
        bg_color = "#FFF5F5" if is_overdue else "#FFFFFF"
        border_width = "2px" if is_overdue else "1px"

        self.setStyleSheet(f"""
            TaskCard {{
                background-color: {bg_color};
                border: {border_width} solid {border_color};
                border-radius: 8px;
            }}
            TaskCard:hover {{
                border-color: {self._accent};
                border-width: 2px;
            }}
        """)

        # Subtle shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(8)
        shadow.setOffset(0, 2)
        shadow.setColor(QColor(0, 0, 0, 20))
        self.setGraphicsEffect(shadow)

    def mouseDoubleClickEvent(self, event):
        """Double-click to edit."""
        self.double_clicked.emit(self._task.id)
        super().mouseDoubleClickEvent(event)
