"""Entry point for the PyQt6 Quadrant Planner."""

import sys
import os

# Ensure the planner/ directory is on sys.path (skip when frozen by PyInstaller)
if not getattr(sys, 'frozen', False):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("四象限日程规划器")

    # Global font
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)

    # Enable high DPI scaling
    app.setStyle("Fusion")

    # Apply Fusion palette tweaks
    from PyQt6.QtGui import QPalette, QColor
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#F5F6FA"))
    palette.setColor(QPalette.ColorRole.WindowText, QColor("#2C3E50"))
    palette.setColor(QPalette.ColorRole.Base, QColor("#FFFFFF"))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#F5F6FA"))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor("#FFFFFF"))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor("#2C3E50"))
    palette.setColor(QPalette.ColorRole.Text, QColor("#2C3E50"))
    palette.setColor(QPalette.ColorRole.Button, QColor("#ECF0F1"))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor("#2C3E50"))
    palette.setColor(QPalette.ColorRole.Highlight, QColor("#3498DB"))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#FFFFFF"))
    app.setPalette(palette)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
