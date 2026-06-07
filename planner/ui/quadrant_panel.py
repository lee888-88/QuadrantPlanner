"""Single quadrant panel: colored title bar + scrollable card area."""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
    QSizePolicy,
)

from models.quadrant import QUADRANT_NAMES, QUADRANT_ADVICE, Quadrant
from models.task import Task
from .task_card import TaskCard


class QuadrantPanel(QFrame):
    """A panel representing one of the four quadrants."""

    # Color scheme for each quadrant
    COLORS = {
        Quadrant.Q1: ("#E74C3C", "#FDEDEC"),  # Red theme
        Quadrant.Q2: ("#F39C12", "#FEF5E7"),  # Amber theme
        Quadrant.Q3: ("#3498DB", "#EBF5FB"),  # Blue theme
        Quadrant.Q4: ("#7F8C8D", "#F2F3F4"),  # Grey theme
    }

    def __init__(self, quadrant: Quadrant, parent=None):
        super().__init__(parent)
        self._quadrant = quadrant
        self._color, self._bg = self.COLORS[quadrant]
        self._card_widgets: list[TaskCard] = []
        self._init_ui()

    def _init_ui(self):
        self.setStyleSheet(
            f"QuadrantPanel {{ background-color: {self._bg}; "
            f"border-radius: 10px; border: 1px solid #E0E0E0; }}"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Title bar
        title_bar = QFrame()
        title_bar.setFixedHeight(52)
        title_bar.setStyleSheet(
            f"background-color: {self._color}; "
            f"border-top-left-radius: 10px; border-top-right-radius: 10px;"
        )
        title_layout = QVBoxLayout(title_bar)
        title_layout.setContentsMargins(12, 4, 12, 4)
        title_layout.setSpacing(1)

        name_label = QLabel(QUADRANT_NAMES[self._quadrant])
        name_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        name_label.setStyleSheet("color: white;")
        title_layout.addWidget(name_label)

        advice_label = QLabel(f"→ {QUADRANT_ADVICE[self._quadrant]}")
        advice_label.setStyleSheet("color: rgba(255,255,255,0.85); font-size: 11px;")
        title_layout.addWidget(advice_label)

        layout.addWidget(title_bar)

        # Scrollable card area
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QScrollBar:vertical { width: 6px; background: transparent; }"
            "QScrollBar::handle:vertical { background: #C0C0C0; border-radius: 3px; }"
        )

        self._card_container = QWidget()
        self._card_container.setStyleSheet("background: transparent;")
        self._card_layout = QVBoxLayout(self._card_container)
        self._card_layout.setContentsMargins(8, 4, 8, 8)
        self._card_layout.setSpacing(6)

        # Operation hint
        self._hint_label = QLabel("💡 双击编辑任务（可推进进度、删除）")
        self._hint_label.setStyleSheet(
            "color: #B0B0B0; font-size: 11px; padding: 2px 4px;"
        )
        self._hint_label.setVisible(False)
        self._card_layout.addWidget(self._hint_label)

        self._card_layout.addStretch()

        self._scroll.setWidget(self._card_container)
        layout.addWidget(self._scroll, 1)

    def set_tasks(self, tasks: list[Task]):
        """Replace all task cards in this panel."""
        # Remove old cards
        for card in self._card_widgets:
            self._card_layout.removeWidget(card)
            card.deleteLater()
        self._card_widgets.clear()

        # Remove old stretch
        if self._card_layout.count() > 0:
            item = self._card_layout.takeAt(self._card_layout.count() - 1)
            if item.spacerItem():
                self._card_layout.removeItem(item)

        # Show/hide hint
        self._hint_label.setVisible(len(tasks) > 0)

        # Add new cards
        for task in tasks:
            card = TaskCard(task, int(self._quadrant))
            card.double_clicked.connect(self._on_double_clicked)
            self._card_layout.addWidget(card)
            self._card_widgets.append(card)

        # Add stretch at the end
        self._card_layout.addStretch()

    def _on_double_clicked(self, task_id: int):
        """Forward the signal up."""
        w = self.window()
        if w and hasattr(w, "edit_task"):
            w.edit_task(task_id)
