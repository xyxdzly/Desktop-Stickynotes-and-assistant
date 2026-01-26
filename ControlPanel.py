# ControlPanel.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QStackedWidget, QLabel, QListWidget, QListWidgetItem,
    QFrame, QToolButton, QDialog, QLineEdit,
    QDialogButtonBox, QDateEdit
)
from PyQt6.QtCore import Qt, QDate, QTimer,QSize
import Tasks


class TaskEditDialog(QDialog):
    def __init__(self, parent=None, task_text="", deadline_str="", is_new=True):
        super().__init__(parent)
        self.setWindowTitle("新建任务" if is_new else "编辑任务")
        self.resize(300, 150)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("任务内容："))
        self.task_input = QLineEdit(task_text)
        layout.addWidget(self.task_input)

        layout.addWidget(QLabel("截止日期："))
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        if deadline_str:
            qdate = QDate.fromString(deadline_str, "yyyy-MM-dd")
            if qdate.isValid():
                self.date_input.setDate(qdate)
        else:
            self.date_input.setDate(QDate.currentDate())
        layout.addWidget(self.date_input)

        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

        self.setLayout(layout)

    def get_data(self):
        return {
            "text": self.task_input.text().strip(),
            "deadline": self.date_input.date().toString("yyyy-MM-dd")
        }


class ControlPanel(QWidget):
    def __init__(self, stickyInstance=None):
        super().__init__()
        self.sticky = stickyInstance
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ===== 左侧导航 =====
        nav_layout = QVBoxLayout()
        nav_layout.setSpacing(0)
        nav_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_notes = QPushButton("便签")
        self.btn_email = QPushButton("邮件检测器")
        self.btn_assistant = QPushButton("虚拟助手")
        self.btn_apikey = QPushButton("API Key")

        for btn in [self.btn_notes, self.btn_email, self.btn_assistant, self.btn_apikey]:
            btn.setFixedHeight(50)
            btn.setStyleSheet("""
                       QPushButton {
                           text-align: left;
                           padding-left: 20px;
                           font-size: 14px;
                           border: none;
                           background-color: #f0f0f0;
                       }
                       QPushButton:hover {
                           background-color: #e0e0e0;
                       }
                       QPushButton:checked {
                           background-color: #d0e0ff;
                           font-weight: bold;
                       }
                   """)
            btn.setCheckable(True)

        self.btn_notes.setChecked(True)
        for btn in [self.btn_notes, self.btn_email, self.btn_assistant, self.btn_apikey]:
            nav_layout.addWidget(btn)
        nav_layout.addStretch()

        # ===== 右侧内容区 =====
        self.stacked_widget = QStackedWidget()

        # 页面 0: 便签
        self.notes_page = self.create_notes_page()
        self.stacked_widget.addWidget(self.notes_page)

        # 页面 1: 邮件检测器
        email_page = QLabel("邮件检测器\n（开发中...）")
        email_page.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stacked_widget.addWidget(email_page)

        # 页面 2: 虚拟助手
        assistant_page = QLabel("虚拟助手\n（开发中...）")
        assistant_page.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stacked_widget.addWidget(assistant_page)

        # 页面 3: API Key
        apikey_page = QLabel("API Key 设置\n（开发中...）")
        apikey_page.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stacked_widget.addWidget(apikey_page)

        # ===== 信号连接 =====
        self.btn_notes.clicked.connect(lambda: self.switch_page(0))
        self.btn_email.clicked.connect(lambda: self.switch_page(1))
        self.btn_assistant.clicked.connect(lambda: self.switch_page(2))
        self.btn_apikey.clicked.connect(lambda: self.switch_page(3))

        main_layout.addLayout(nav_layout, 1)
        main_layout.addWidget(self.stacked_widget, 4)
        self.setLayout(main_layout)
        self.setStyleSheet("background: white;")

    def switch_page(self, index):
        buttons = [self.btn_notes, self.btn_email, self.btn_assistant, self.btn_apikey]
        for i, btn in enumerate(buttons):
            btn.setChecked(i == index)
        self.stacked_widget.setCurrentIndex(index)
        if index == 0:
            self.refresh_notes()

    def create_notes_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(10, 10, 10, 10)

        title = QLabel("任务列表")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)

        self.notes_list = QListWidget()

        add_btn = QPushButton("+ 新建任务")
        add_btn.clicked.connect(self.open_add_task_dialog)
        add_btn.setStyleSheet("""
            QPushButton {
                background: #e0f0ff; border: 1px solid #aaa;
                border-radius: 6px; padding: 6px; font-size: 13px;
            }
            QPushButton:hover { background: #d0e8ff; }
        """)

        layout.addWidget(title)
        layout.addWidget(divider)
        layout.addWidget(self.notes_list)
        layout.addWidget(add_btn)
        self.load_notes()
        return page

    def load_notes(self):
        self.notes_list.clear()
        tasks = Tasks.getTaskList()  # 只返回未完成任务
        for task in tasks:
            self.add_task_item(task["task"], task["deadline"])

    def add_task_item(self, text, deadline):
        item = QListWidgetItem()
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(8)

        # 任务标签
        label_text = f"{text}  {deadline}"
        label = QLabel(label_text)
        label.setWordWrap(True)
        label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        label.setFixedWidth(240)
        label.setStyleSheet("font-size: 12px;")

        # ✔ 完成按钮
        complete_btn = QToolButton()
        complete_btn.setText("✔")
        complete_btn.setFixedSize(20, 20)
        complete_btn.setStyleSheet("""
            QToolButton {
                background: #FFD700; border: none; border-radius: 4px;
                color: black; font-weight: bold; font-size: 10px;
            }
            QToolButton:hover { background: #FFA500; }
        """)
        complete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        complete_btn.setVisible(False)
        complete_btn.clicked.connect(
            lambda: self.on_task_completed(text, deadline, item, widget)
        )

        # 双击编辑
        def on_double_click(e):
            self.open_edit_task_dialog(text, deadline, item, widget)
        label.mouseDoubleClickEvent = on_double_click
        label.setCursor(Qt.CursorShape.PointingHandCursor)

        layout.addWidget(label)
        layout.addStretch()
        layout.addWidget(complete_btn)

        # 悬停显示按钮
        widget.enterEvent = lambda e: complete_btn.setVisible(True)
        widget.leaveEvent = lambda e: complete_btn.setVisible(False)

        # 设置高度
        label.adjustSize()
        total_height = label.height() + 12
        item.setSizeHint(QSize(0, max(total_height, 36)))

        self.notes_list.addItem(item)
        self.notes_list.setItemWidget(item, widget)

    def refresh_notes(self):
        self.load_notes()
        if self.sticky:
            self.sticky.load_tasks()

    def open_add_task_dialog(self):
        dialog = TaskEditDialog(self, is_new=True)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            if data["text"]:
                Tasks.addTask(data["text"], data["deadline"])
                self.refresh_notes()

    def open_edit_task_dialog(self, old_text, old_deadline, item, widget):
        dialog = TaskEditDialog(self, task_text=old_text, deadline_str=old_deadline, is_new=False)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_data = dialog.get_data()
            if new_data["text"]:
                # 先删除旧的，再添加新的
                Tasks.deleteTask(old_text, old_deadline)
                Tasks.addTask(new_data["text"], new_data["deadline"])
                self.refresh_notes()

    def on_task_completed(self, text, deadline, item, widget):
        Tasks.deleteTask(text, deadline)
        self.refresh_notes()  # 安全、可靠、同步 sticky