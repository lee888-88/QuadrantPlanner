"""Main window: toolbar + 2x2 quadrant grid + status bar."""

from datetime import datetime

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QAction, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStatusBar,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from models.task import TaskManager, TaskType
from models.quadrant import should_show, classify, Quadrant
from storage.csv_storage import load_tasks, save_tasks
from .quadrant_panel import QuadrantPanel
from .task_dialog import TaskDialog
from .all_tasks_dialog import AllTasksDialog


class MainWindow(QMainWindow):
    """The main application window."""

    def __init__(self):
        super().__init__()
        self._manager = TaskManager()
        self._all_tasks_dialog = None

        self.setWindowTitle("四象限日程规划器")
        self.setMinimumSize(1100, 750)
        self.resize(1280, 850)

        self._init_central()
        self._init_toolbar()
        self._init_statusbar()
        self._apply_global_style()

        # Load data
        self._load_data()
        self._refresh_all()

        # Auto-save timer: save every 30 seconds if there are unsaved changes
        self._dirty = False
        self._save_timer = QTimer(self)
        self._save_timer.timeout.connect(self._auto_save)
        self._save_timer.start(30000)

    # ---- Style ----

    def _apply_global_style(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F5F6FA;
            }
        """)

    # ---- Central Widget & Quadrant Grid ----

    def _init_central(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(16, 0, 16, 0)
        main_layout.setSpacing(8)

        # Today label
        today_label = QLabel(datetime.now().strftime("📅 今天: %Y年%m月%d日"))
        today_label.setFont(QFont("Microsoft YaHei", 11))
        today_label.setStyleSheet("color: #7F8C8D; padding: 4px 0;")
        today_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        main_layout.addWidget(today_label)

        # Quadrant grid: 2x2
        grid = QGridLayout()
        grid.setSpacing(8)

        self._panels: dict[Quadrant, QuadrantPanel] = {}
        for q in Quadrant:
            panel = QuadrantPanel(q)
            self._panels[q] = panel
            row = 0 if q in (Quadrant.Q1, Quadrant.Q2) else 1
            col = 0 if q in (Quadrant.Q1, Quadrant.Q3) else 1
            grid.addWidget(panel, row, col)

        # Equal stretch for all 4 cells
        grid.setRowStretch(0, 1)
        grid.setRowStretch(1, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        main_layout.addLayout(grid, 1)

    # ---- Toolbar ----

    def _init_toolbar(self):
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setStyleSheet(
            "QToolBar { background-color: white; border-bottom: 1px solid #E0E0E0; "
            "padding: 4px 12px; spacing: 12px; }"
        )
        toolbar.setIconSize(toolbar.iconSize() * 0)  # We use text buttons

        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, toolbar)

        # Add task button
        add_btn = QPushButton("＋ 添加任务")
        add_btn.setFixedHeight(36)
        add_btn.setStyleSheet(
            "QPushButton { background-color: #3498DB; color: white; "
            "border: none; border-radius: 8px; padding: 0 20px; "
            "font-size: 13px; font-weight: bold; }"
            "QPushButton:hover { background-color: #2980B9; }"
            "QPushButton:pressed { background-color: #1C6EA4; }"
        )
        add_btn.clicked.connect(self.add_task)
        toolbar.addWidget(add_btn)

        toolbar.addSeparator()

        # All tasks button
        all_btn = QPushButton("📋 全部任务")
        all_btn.setFixedHeight(36)
        all_btn.setStyleSheet(
            "QPushButton { background-color: transparent; color: #2C3E50; "
            "border: 1px solid #D5D8DC; border-radius: 8px; padding: 0 16px; "
            "font-size: 13px; }"
            "QPushButton:hover { background-color: #ECF0F1; }"
        )
        all_btn.clicked.connect(self.show_all_tasks)
        toolbar.addWidget(all_btn)

        # Spacer -> pushes title right
        spacer = QWidget()
        spacer.setSizePolicy(
            spacer.sizePolicy().Policy.Expanding,
            spacer.sizePolicy().Policy.Preferred,
        )
        toolbar.addWidget(spacer)

        # App title on the right side of toolbar
        title = QLabel("四象限日程规划器")
        title.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #2C3E50; padding-right: 8px;")
        toolbar.addWidget(title)

    # ---- Status Bar ----

    def _init_statusbar(self):
        self._status_label = QLabel()
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status_label.setStyleSheet(
            "color: #7F8C8D; font-size: 12px; padding: 4px;"
        )
        status = QStatusBar()
        status.setStyleSheet("QStatusBar { background: #ECF0F1; border-top: 1px solid #E0E0E0; }")
        status.addWidget(self._status_label, 1)
        self.setStatusBar(status)
        self._update_status()

    # ---- Data Operations ----

    def _load_data(self):
        tasks = load_tasks()
        if tasks:
            self._manager.set_tasks(tasks)
            self._status_label.setText(
                f"已加载 {len(tasks)} 个任务 | 数据文件: tasks.csv"
            )
        else:
            self._status_label.setText("未找到数据文件，将创建新文件")

    def _save_data(self):
        if not save_tasks(self._manager.tasks):
            self._status_label.setText("⚠ 保存失败！")
            return False
        self._dirty = False
        return True

    def _auto_save(self):
        if self._dirty:
            self._save_data()
            self._update_status()

    def _mark_dirty(self):
        self._dirty = True

    def _refresh_all(self):
        """Refresh all quadrant panels and status."""
        # Classify all visible tasks
        quad_tasks: dict[Quadrant, list] = {q: [] for q in Quadrant}
        for t in self._manager.tasks:
            if should_show(t):
                q = classify(t)
                quad_tasks[q].append(t)

        for q, panel in self._panels.items():
            panel.set_tasks(quad_tasks[q])

        self._update_status()

        # Refresh the all-tasks dialog if it's open
        if self._all_tasks_dialog and self._all_tasks_dialog.isVisible():
            self._all_tasks_dialog.refresh()

    def _update_status(self):
        total = self._manager.count()
        pending = self._manager.pending_count()
        done = self._manager.done_count()
        self._status_label.setText(
            f"共 {total} 个任务 | 未完成: {pending} | 已完成: {done}"
        )

    # ---- Public Action Methods (called from child widgets) ----

    def add_task(self):
        """Open add task dialog."""
        dialog = TaskDialog(self, title="添加新任务")
        if dialog.exec() != TaskDialog.DialogCode.Accepted:
            return

        data = dialog.get_task_data()
        task = self._manager.add_task(
            name=data["name"],
            start_time=data["start_time"],
            deadline=data["deadline"],
            importance=data["importance"],
            task_type=data["task_type"],
        )
        self._mark_dirty()
        self._save_data()
        self._refresh_all()
        self._status_label.setText(f"✅ 任务已添加！(ID: {task.id})")

    def edit_task(self, task_id: int):
        """Open edit task dialog for a specific task."""
        task = self._manager.find_by_id(task_id)
        if not task:
            return

        dialog = TaskDialog(self, task=task, title=f"编辑任务 #{task_id}")
        if dialog.exec() != TaskDialog.DialogCode.Accepted:
            return

        action = dialog.action()

        if action == TaskDialog.ACCEPTED_DELETE:
            self._delete_with_confirm(task)
            return

        if action == TaskDialog.ACCEPTED_ADVANCE:
            self._do_advance(task)
            return

        # ACCEPTED_SAVE — apply edits
        data = dialog.get_task_data()
        task.name = data["name"]
        task.start_time = data["start_time"]
        task.deadline = data["deadline"]
        task.importance = data["importance"]
        if task.task_type != data["task_type"]:
            task.task_type = data["task_type"]
            task.progress = 0
        self._mark_dirty()
        self._save_data()
        self._refresh_all()
        self._status_label.setText(f"✅ 任务 #{task_id} 已更新")

    def _delete_with_confirm(self, task: Task):
        """Delete a task with confirmation dialog."""
        reply = QMessageBox.question(
            self, "删除任务",
            f"确认删除任务 #{task.id}「{task.name}」？\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._manager.delete_task(task.id)
            self._mark_dirty()
            self._save_data()
            self._refresh_all()
            self._status_label.setText(f"🗑 任务 #{task.id} 已删除")

    def _do_advance(self, task: Task):
        """Advance task progress (inline, no extra dialog)."""
        if task.done:
            return

        if task.task_type == TaskType.SHORT:
            msg = f"将短期任务「{task.name}」标记为完成？"
        else:
            stages = {0: "前期", 1: "中期", 2: "后期"}
            if task.progress < 2:
                next_stage = stages[task.progress + 1]
                msg = f"将「{task.name}」从【{stages[task.progress]}】推进到【{next_stage}】？"
            else:
                msg = f"将「{task.name}」标记为完成？"

        reply = QMessageBox.question(
            self, "推进进度", msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        if self._manager.advance_progress(task.id):
            self._mark_dirty()
            self._save_data()
            self._refresh_all()
            self._status_label.setText(f"✅ 任务 #{task.id} 进度已更新")

    def advance_progress(self, task_id: int):
        """Advance task progress."""
        task = self._manager.find_by_id(task_id)
        if not task:
            return

        if task.done:
            QMessageBox.information(self, "提示", "该任务已完成，无需推进。")
            return

        # Confirm message
        if task.task_type == TaskType.SHORT:
            msg = f"将短期任务「{task.name}」标记为完成？"
        else:
            stages = {0: "前期", 1: "中期", 2: "后期"}
            if task.progress < 2:
                next_stage = stages[task.progress + 1]
                msg = f"将长期任务「{task.name}」从【{stages[task.progress]}】推进到【{next_stage}】？"
            else:
                msg = f"将长期任务「{task.name}」标记为完成？"

        reply = QMessageBox.question(
            self, "推进进度", msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        if self._manager.advance_progress(task_id):
            self._mark_dirty()
            self._save_data()
            self._refresh_all()
            self._status_label.setText(f"✅ 任务 #{task_id} 进度已更新")
        else:
            QMessageBox.information(self, "提示", "推进失败（可能已完成）。")

    def delete_task(self, task_id: int):
        """Delete a task with confirmation."""
        task = self._manager.find_by_id(task_id)
        if not task:
            return

        reply = QMessageBox.question(
            self, "删除任务",
            f"确认删除任务 #{task_id}「{task.name}」？\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        if self._manager.delete_task(task_id):
            self._mark_dirty()
            self._save_data()
            self._refresh_all()
            self._status_label.setText(f"🗑 任务 #{task_id} 已删除")

    def show_all_tasks(self):
        """Open the all-tasks dialog."""
        if self._all_tasks_dialog is None or not self._all_tasks_dialog.isVisible():
            self._all_tasks_dialog = AllTasksDialog(self._manager, self)
        self._all_tasks_dialog.show()
        self._all_tasks_dialog.raise_()
        self._all_tasks_dialog.refresh()

    # ---- Lifecycle ----

    def closeEvent(self, event):
        """Save data before closing."""
        self._save_data()
        event.accept()
