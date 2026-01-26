import sys
from StickyNotes import StickyNote
from ControlPanel import ControlPanel
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QListWidget, QListWidgetItem, QToolButton, QFrame
)




def main():
    app = QApplication(sys.argv)

    # 创建便签窗口（浮动、置顶）
    sticky = StickyNote()
    sticky.show()

    # 创建控制面板（主窗口）
    control_panel = ControlPanel(stickyInstance=sticky)
    control_panel.setWindowTitle("任务控制中心")
    control_panel.resize(800, 500)
    control_panel.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()