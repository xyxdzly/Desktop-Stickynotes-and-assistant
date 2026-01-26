import sys
from PyQt6.QtCore import Qt, QPoint, QSize, QTimer
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QListWidget, QListWidgetItem, QToolButton, QFrame
)
import sqlite3

import Tasks


class StickyNote(QWidget):
    def __init__(self):
        super().__init__()
        self._drag_pos = None
        self._collapsed = False

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )

        # self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        # ===== Header =====
        self.header = QWidget()
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(10, 8, 10, 8)
        header_layout.setSpacing(8)

        self.title = QLabel("任务列表")
        self.btn_collapse = QToolButton()
        self.btn_collapse.setText("–")
        self.btn_collapse.clicked.connect(self.toggle_collapse)
        self.btn_collapse.setCursor(Qt.CursorShape.PointingHandCursor)

        header_layout.addWidget(self.title)
        header_layout.addStretch(1)
        header_layout.addWidget(self.btn_collapse)

        # ===== 分隔线（黑色横线）=====
        self.divider = QFrame()
        self.divider.setFrameShape(QFrame.Shape.HLine)
        self.divider.setFrameShadow(QFrame.Shadow.Sunken)
        self.divider.setStyleSheet("color: black;")  # 控制线条颜色

        # ===== Task List =====
        self.listw = QListWidget()
        self.listw.setMouseTracking(True)
        self.load_tasks()

        # ===== Root Layout =====
        root = QVBoxLayout()
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(6)
        root.addWidget(self.header)
        root.addWidget(self.divider)      # ← 添加分隔线
        root.addWidget(self.listw)
        self.setLayout(root)

        # ===== UI Style =====
        self.setStyleSheet("""
            StickyNote {
                background: #FFFFE0;  /* 淡黄色 */
                border: 1px solid #ccc;
                border-radius: 14px;
            }
            QLabel {
                color: black;
                font-size: 13px;
                font-weight: 600;
            }
            QToolButton {
                color: black;
                background: #f0f0f0;
                border: 1px solid #ccc;
                border-radius: 8px;
                padding: 2px 8px;
                font-size: 14px;
            }
            QToolButton:hover {
                background: #e0e0e0;
            }
            QListWidget {
                background: transparent;
                color: black;
                border: none;
                font-size: 12px;
                outline: 0;  /* 去掉虚线焦点框 */
            }
            QListWidget::item {
                padding: 6px;
                border-radius: 6px;
                margin: 1px 0;
            }
            QListWidget::item:hover {
                background: #FFFACD;  /* 悬停高亮：淡黄色变体 */
            }
            QListWidget::item:selected {
                background: #FFD700;  /* 选中高亮：金色 */
            }
        """)

        self.resize(320, 260)
        self.move(80, 80)

        # 绑定拖拽事件到 header
        self.header.mousePressEvent = self._header_mousePressEvent
        self.header.mouseMoveEvent = self._header_mouseMoveEvent
        self.header.mouseReleaseEvent = self._header_mouseReleaseEvent


    def load_tasks(self):
        print("try load")
        tasks = Tasks.getTaskList()

        tasks.sort(key=lambda x: x.get("deadline",""))
        self.listw.clear()
        for task in tasks:
            print(task)
            #full_text = f"{task['task']}  {task['deadline']}"
            self.add_task_item(task.get("task",""),task.get("deadline"), completed=task.get("completed", False))


    def toggle_collapse(self):
        self._collapsed = not self._collapsed
        self.listw.setVisible(not self._collapsed)
        self.divider.setVisible(not self._collapsed)  # 同步隐藏/显示分隔线
        self.btn_collapse.setText("+" if self._collapsed else "–")

        if self._collapsed:
            self.setFixedHeight(self.header.sizeHint().height() + 20)
        else:
            self.setMinimumHeight(180)
            self.setMaximumHeight(16777215)
            self.resize(self.width(), 260)

    def add_task_item(self, text, date_str, completed=False):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(8)

        # 左侧：任务内容
        content_label = QLabel(text)
        content_label.setWordWrap(True)
        content_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        content_label.setStyleSheet("color: black; font-size: 12px;")
        content_label.setFixedWidth(200)  # 限制内容宽度，给日期留空间

        # 右侧：日期（固定宽度 + 靠右）
        date_label = QLabel(date_str)
        date_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        date_label.setStyleSheet("color: gray; font-size: 10px; font-weight: normal;")
        date_label.setFixedWidth(60)  # 固定日期宽度，确保完整显示

        # 按钮（不变）
        button = QToolButton()
        button.setText("✔")
        button.setFixedSize(20, 20)
        button.setVisible(False)
        button.clicked.connect(lambda _, l=content_label, b=button, t=text: self.on_task_completed(t,date_str, l, b))

        # 布局顺序：内容 + 日期 + 按钮
        layout.addWidget(content_label)
        layout.addStretch()  # 让按钮靠右
        layout.addWidget(date_label)
        layout.addWidget(button)

        # 设置 item 高度（根据内容计算）
        content_label.adjustSize()
        total_height = content_label.height() + 12
        item = QListWidgetItem()
        item.setSizeHint(QSize(0, max(total_height, 36)))

        # 悬停显示按钮
        widget.enterEvent = lambda e: button.setVisible(True)
        widget.leaveEvent = lambda e: button.setVisible(False)

        self.listw.addItem(item)
        self.listw.setItemWidget(item, widget)

    #勾选complete task
    def on_task_completed(self, task_text, date, label, button):
        if not button.isVisible():
            return

        font = label.font()
        font.setStrikeOut(True)
        label.setFont(font)
        button.setVisible(False)

        current_widget = label.parentWidget()

        #user should see the completion of task so ..
        def delayed_remove():
            Tasks.deleteTask(task_text,date)
            for i in range(self.listw.count()):
                if self.listw.itemWidget(self.listw.item(i)) is current_widget:
                    self.listw.takeItem(i)
                    break

        QTimer.singleShot(400, delayed_remove)


    # ===== Dragging only on header =====
    def _header_mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.activateWindow()
            self.setFocus()
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def _header_mouseMoveEvent(self, event):
        if self._drag_pos is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def _header_mouseReleaseEvent(self, event):
        self._drag_pos = None
        event.accept()
