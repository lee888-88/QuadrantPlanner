"""Add/Edit task dialog."""

from datetime import datetime

from PyQt6.QtCore import Qt, QDate, QTime, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTimeEdit,
    QVBoxLayout,
    QWidget,
)

from models.task import Task, TaskType


class _StarButton(QPushButton):
    """A single clickable star with hover signal."""
    entered = pyqtSignal()
    left = pyqtSignal()

    def enterEvent(self, event):
        self.entered.emit()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.left.emit()
        super().leaveEvent(event)


class TaskDialog(QDialog):
    """Modal dialog for adding a new task or editing an existing one."""

    # Custom return codes for edit mode actions
    ACCEPTED_SAVE = 1      # save edits
    ACCEPTED_ADVANCE = 2   # advance progress
    ACCEPTED_DELETE = 3    # delete task

    def __init__(self, parent=None, task: Task = None, title="添加新任务"):
        super().__init__(parent)
        self._task = task
        self._editing = task is not None
        self._action = self.ACCEPTED_SAVE  # default
        self.setWindowTitle(title)
        self.setMinimumWidth(450)
        self.setModal(True)
        self._init_ui()

        if task:
            self._populate_from_task(task)

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        title_label = QLabel(self.windowTitle())
        title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #2C3E50;")
        layout.addWidget(title_label)

        # Form
        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # Task name
        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText("输入任务名称...")
        self._name_edit.setMaxLength(128)
        self._name_edit.setStyleSheet(
            "QLineEdit { padding: 8px; border: 1px solid #D5D8DC; "
            "border-radius: 6px; font-size: 13px; }"
            "QLineEdit:focus { border-color: #3498DB; }"
        )
        form.addRow("任务名称:", self._name_edit)

        # Task type
        self._type_combo = QComboBox()
        self._type_combo.addItems(["短期任务", "长期任务"])
        self._type_combo.setCurrentIndex(0)
        self._type_combo.setStyleSheet(
            "QComboBox { padding: 6px; border: 1px solid #D5D8DC; "
            "border-radius: 6px; font-size: 13px; }"
        )
        form.addRow("任务类型:", self._type_combo)

        # Start date & time
        start_layout = QHBoxLayout()
        self._start_date = self._make_date_edit()
        self._start_time = self._make_time_edit()
        start_layout.addWidget(self._start_date)
        start_layout.addWidget(QLabel("  "))
        start_layout.addWidget(self._start_time)
        form.addRow("开始时间:", start_layout)

        # Deadline date & time
        deadline_layout = QHBoxLayout()
        self._deadline_date = self._make_date_edit()
        self._deadline_time = self._make_time_edit()
        deadline_layout.addWidget(self._deadline_date)
        deadline_layout.addWidget(QLabel("  "))
        deadline_layout.addWidget(self._deadline_time)
        form.addRow("截止时间:", deadline_layout)

        # Importance star rating (clickable stars)
        self._importance = 3  # default 3 stars
        importance_layout = QHBoxLayout()
        importance_layout.setSpacing(4)
        self._star_buttons: list[_StarButton] = []
        for i in range(1, 6):
            star_btn = _StarButton("☆")
            star_btn.setFixedSize(32, 32)
            star_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            star_btn.setFlat(True)
            star_btn.setStyleSheet(
                "QPushButton { font-size: 22px; border: none; "
                "background: transparent; color: #BDC3C7; }"
            )
            star_btn.clicked.connect(lambda checked, idx=i: self._on_star_clicked(idx))
            star_btn.entered.connect(lambda idx=i: self._on_star_hover(idx))
            star_btn.left.connect(self._on_star_leave)
            self._star_buttons.append(star_btn)
            importance_layout.addWidget(star_btn)

        self._importance_text = QLabel("(3 分)")
        self._importance_text.setStyleSheet("color: #7F8C8D; font-size: 12px;")
        importance_layout.addWidget(self._importance_text)
        importance_layout.addStretch()

        self._update_stars(self._importance)
        form.addRow("重要程度:", importance_layout)

        layout.addLayout(form)
        layout.addSpacing(8)

        # Bottom buttons area
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        # --- Edit-mode only: advance + delete on the left ---
        self._advance_btn = QPushButton("推进进度")
        self._advance_btn.setStyleSheet(
            "QPushButton { background-color: #27AE60; color: white; "
            "border: none; border-radius: 6px; padding: 8px 16px; "
            "font-size: 13px; }"
            "QPushButton:hover { background-color: #219A52; }"
        )
        self._advance_btn.clicked.connect(self._on_advance)
        self._advance_btn.setVisible(False)

        self._delete_btn = QPushButton("删除任务")
        self._delete_btn.setStyleSheet(
            "QPushButton { background-color: #E74C3C; color: white; "
            "border: none; border-radius: 6px; padding: 8px 16px; "
            "font-size: 13px; }"
            "QPushButton:hover { background-color: #C0392B; }"
        )
        self._delete_btn.clicked.connect(self._on_delete)
        self._delete_btn.setVisible(False)

        btn_layout.addWidget(self._advance_btn)
        btn_layout.addWidget(self._delete_btn)
        btn_layout.addStretch()

        # --- OK / Cancel on the right ---
        save_text = "保存修改" if self._editing else "添加任务"
        ok_btn = QPushButton(save_text)
        ok_btn.setStyleSheet(
            "QPushButton { background-color: #3498DB; color: white; "
            "border: none; border-radius: 6px; padding: 8px 24px; "
            "font-size: 13px; font-weight: bold; }"
            "QPushButton:hover { background-color: #2980B9; }"
        )
        ok_btn.clicked.connect(self._validate_and_accept)

        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(
            "QPushButton { background-color: #ECF0F1; color: #7F8C8D; "
            "border: none; border-radius: 6px; padding: 8px 24px; "
            "font-size: 13px; }"
            "QPushButton:hover { background-color: #D5D8DC; }"
        )
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        # Show advance/delete only when editing
        if self._editing:
            self._advance_btn.setVisible(True)
            self._delete_btn.setVisible(True)
            self._update_advance_text()

    @staticmethod
    def _make_date_edit():
        edit = QDateEdit()
        edit.setCalendarPopup(True)
        edit.setDate(QDate.currentDate())
        edit.setDisplayFormat("yyyy-MM-dd")
        edit.setStyleSheet(
            "QDateEdit { padding: 6px; border: 1px solid #D5D8DC; "
            "border-radius: 6px; font-size: 13px; }"
        )
        return edit

    @staticmethod
    def _make_time_edit():
        edit = QTimeEdit()
        edit.setTime(QTime.currentTime())
        edit.setDisplayFormat("HH:mm")
        edit.setStyleSheet(
            "QTimeEdit { padding: 6px; border: 1px solid #D5D8DC; "
            "border-radius: 6px; font-size: 13px; }"
        )
        return edit

    def _update_stars(self, rating: int):
        """Refresh all star buttons to reflect current rating."""
        for i, btn in enumerate(self._star_buttons):
            if i < rating:
                btn.setText("★")
                btn.setStyleSheet(
                    "QPushButton { font-size: 22px; border: none; "
                    "background: transparent; color: #F1C40F; }"
                )
            else:
                btn.setText("☆")
                btn.setStyleSheet(
                    "QPushButton { font-size: 22px; border: none; "
                    "background: transparent; color: #BDC3C7; }"
                )
        self._importance_text.setText(f"({rating} 分)")

    def _on_star_hover(self, rating: int):
        """Preview stars on hover."""
        for i, btn in enumerate(self._star_buttons):
            if i < rating:
                btn.setText("★")
                btn.setStyleSheet(
                    "QPushButton { font-size: 22px; border: none; "
                    "background: transparent; color: #F1C40F; }"
                )

    def _on_star_leave(self):
        """Restore stars to current rating on mouse leave."""
        self._update_stars(self._importance)

    def _on_star_clicked(self, rating: int):
        """Set the importance rating on click."""
        self._importance = rating
        self._update_stars(rating)

    def _populate_from_task(self, task: Task):
        self._name_edit.setText(task.name)
        self._type_combo.setCurrentIndex(task.task_type)
        self._start_date.setDate(
            QDate(task.start_time.year, task.start_time.month, task.start_time.day)
        )
        self._start_time.setTime(
            QTime(task.start_time.hour, task.start_time.minute)
        )
        self._deadline_date.setDate(
            QDate(task.deadline.year, task.deadline.month, task.deadline.day)
        )
        self._deadline_time.setTime(
            QTime(task.deadline.hour, task.deadline.minute)
        )
        self._importance = task.importance
        self._update_stars(self._importance)

    def _validate_and_accept(self):
        name = self._name_edit.text().strip()
        if not name:
            self._name_edit.setStyleSheet(
                "QLineEdit { padding: 8px; border: 2px solid #E74C3C; "
                "border-radius: 6px; font-size: 13px; }"
            )
            return

        start_dt = self.get_start_datetime()
        deadline_dt = self.get_deadline_datetime()
        if deadline_dt <= start_dt:
            self._deadline_date.setStyleSheet(
                "QDateEdit { padding: 6px; border: 2px solid #E74C3C; "
                "border-radius: 6px; font-size: 13px; }"
            )
            return

        self._action = self.ACCEPTED_SAVE
        self.accept()

    def _on_advance(self):
        self._action = self.ACCEPTED_ADVANCE
        self.accept()

    def _on_delete(self):
        self._action = self.ACCEPTED_DELETE
        self.accept()

    def _update_advance_text(self):
        """Set the advance button text based on task state."""
        if self._task and not self._task.done:
            if self._task.task_type == TaskType.SHORT:
                self._advance_btn.setText("✅ 标记完成")
            else:
                stages = {0: "前期", 1: "中期", 2: "后期"}
                if self._task.progress < 2:
                    next_stage = stages[self._task.progress + 1]
                    self._advance_btn.setText(f"⬆ 推进 → {next_stage}")
                else:
                    self._advance_btn.setText("✅ 标记完成")
        else:
            self._advance_btn.setVisible(False)

    def action(self) -> int:
        """Get which action triggered the accept: save / advance / delete."""
        return self._action

    def get_start_datetime(self) -> datetime:
        d = self._start_date.date()
        t = self._start_time.time()
        return datetime(d.year(), d.month(), d.day(), t.hour(), t.minute())

    def get_deadline_datetime(self) -> datetime:
        d = self._deadline_date.date()
        t = self._deadline_time.time()
        return datetime(d.year(), d.month(), d.day(), t.hour(), t.minute())

    def get_task_data(self) -> dict:
        """Return a dict with all task form values."""
        return {
            "name": self._name_edit.text().strip(),
            "start_time": self.get_start_datetime(),
            "deadline": self.get_deadline_datetime(),
            "importance": self._importance,
            "task_type": self._type_combo.currentIndex(),
        }
