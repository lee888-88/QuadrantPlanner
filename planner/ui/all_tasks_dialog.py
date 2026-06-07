"""Dialog showing all tasks in a table view."""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from models.task import Task, TaskManager


class AllTasksDialog(QDialog):
    """Modal dialog showing all tasks in a table with statistics footer."""

    def __init__(self, task_manager: TaskManager, parent=None):
        super().__init__(parent)
        self._manager = task_manager
        self.setWindowTitle("全部任务")
        self.setMinimumSize(800, 500)
        self.setModal(False)  # Allow interacting with main window
        self._init_ui()
        self._refresh()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Title
        title = QLabel("📋 全部任务")
        title.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #2C3E50;")
        layout.addWidget(title)

        # Table
        self._table = QTableWidget()
        self._table.setColumnCount(8)
        self._table.setHorizontalHeaderLabels([
            "ID", "名称", "类型", "重要度", "进度", "开始时间", "截止时间", "状态"
        ])
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self._table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #E0E0E0;
                border-radius: 6px;
                gridline-color: #F0F0F0;
                font-size: 12px;
            }
            QTableWidget::item {
                padding: 6px;
            }
            QHeaderView::section {
                background-color: #F5F6FA;
                padding: 6px;
                border: none;
                border-bottom: 2px solid #3498DB;
                font-weight: bold;
                color: #2C3E50;
            }
            QTableWidget::item:alternate {
                background-color: #FAFAFA;
            }
        """)
        layout.addWidget(self._table)

        # Statistics footer
        self._stats_label = QLabel()
        self._stats_label.setStyleSheet(
            "color: #7F8C8D; font-size: 12px; padding: 4px 0;"
        )
        layout.addWidget(self._stats_label)

        # Close button
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText("关闭")
        buttons.button(QDialogButtonBox.StandardButton.Close).setStyleSheet(
            "QPushButton { background-color: #ECF0F1; color: #7F8C8D; "
            "border: none; border-radius: 6px; padding: 8px 24px; "
            "font-size: 13px; }"
            "QPushButton:hover { background-color: #D5D8DC; }"
        )
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _refresh(self):
        """Reload table data from task manager."""
        tasks = self._manager.tasks
        self._table.setRowCount(len(tasks))

        for row, task in enumerate(tasks):
            self._table.setItem(row, 0, QTableWidgetItem(str(task.id)))
            self._table.setItem(row, 1, QTableWidgetItem(task.name))
            self._table.setItem(row, 2, QTableWidgetItem(task.type_str()))

            stars = "★" * task.importance + "☆" * (5 - task.importance)
            stars_item = QTableWidgetItem(stars)
            stars_item.setForeground(QColor("#F1C40F"))
            self._table.setItem(row, 3, stars_item)

            self._table.setItem(row, 4, QTableWidgetItem(task.progress_str()))

            start_str = task.start_time.strftime("%Y-%m-%d %H:%M")
            self._table.setItem(row, 5, QTableWidgetItem(start_str))

            deadline_str = task.deadline.strftime("%Y-%m-%d %H:%M")
            deadline_item = QTableWidgetItem(deadline_str)
            if task.deadline < task.start_time:
                deadline_item.setForeground(QColor("#E74C3C"))
            self._table.setItem(row, 6, deadline_item)

            # Status column
            from datetime import datetime
            if task.done:
                status = "✅ 已完成"
            elif task.start_time > datetime.now():
                status = "⏳ 待开始"
            elif task.deadline < datetime.now():
                status = "⚠ 已超时"
            else:
                status = "▶ 进行中"
            self._table.setItem(row, 7, QTableWidgetItem(status))

        # Statistics
        total = self._manager.count()
        pending = self._manager.pending_count()
        done = self._manager.done_count()
        long_count = self._manager.long_count()
        self._stats_label.setText(
            f"共 {total} 个任务 | 未完成: {pending} | 已完成: {done} | 长期任务: {long_count}"
        )

    def refresh(self):
        """Public method to refresh data from TaskManager."""
        self._refresh()
