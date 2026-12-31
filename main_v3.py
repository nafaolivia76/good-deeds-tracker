import sys
from PyQt5.QtWidgets import QApplication, QStackedWidget, QWidget, QVBoxLayout, QPushButton, QLabel
from PyQt5.QtCore import Qt

from login_screen_v3 import LoginScreen
from input_screen_v3 import InputScreen
from history_screen_v3 import HistoryScreen
from calendar_screen_v3 import CalendarScreen

class MainMenu(QWidget):
    def __init__(self, stack):
        super().__init__()
        self.stack = stack
        layout = QVBoxLayout()

        title = QLabel("GOOD DEEDS TRACKER")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 36px; font-weight: bold; color: #733c15;")

        subtitle1 = QLabel("Small Kindness, Big Impact✨")
        subtitle1.setAlignment(Qt.AlignCenter)
        subtitle1.setStyleSheet("font-size: 18px; color: #8B4513;")

        subtitle2 = QLabel("Selamat Datang di GOOD DEEDS TRACKER! \nAplikasi ini dibuat untuk membantu kamu mencatat kebaikan kecil \nyang kamu lakukan setiap hari.Walaupun sederhana, kebaikan kecil bisa memberi \ndampak besar untuk diri sendiri, orang lain, dan lingkungan. ")
        subtitle2.setAlignment(Qt.AlignCenter)
        subtitle2.setStyleSheet("font-size: 18px; color: #8B4513;")
        
        start_btn = QPushButton("🚀Start Your Kindness Journey")
        start_btn.setStyleSheet("""
            QPushButton {
                background-color: #ab5b35;
                color: white;
                border: none;
                padding: 15px 30px;
                font-size: 18px;
                font-weight: bold;
                border-radius: 25px;
            }
            QPushButton:hover {
                background-color: #75432b;
            }
            QPushButton:pressed {
                background-color: #4f2815;
            }
        """)
        start_btn.clicked.connect(self.start)
        layout.addStretch(1)
        layout.addWidget(title)
        layout.addSpacing(20)
        layout.addWidget(subtitle1)
        layout.addSpacing(10)
        layout.addWidget(subtitle2)
        layout.addSpacing(40)
        layout.addWidget(start_btn, alignment=Qt.AlignCenter)
        layout.addStretch(1)
        self.setLayout(layout)
    def start(self):
        self.stack.setCurrentWidget(self.stack.login)

import data_manager_v3 as db

STYLE = """
QWidget { background:#FFF8DC; color:#733c15; font-size:14px; }
QLabel#title { font-size:26px; font-weight:bold; }
QLineEdit, QComboBox { background:white; border:2px solid #733c15; border-radius:8px; padding:7px; }
QPushButton { background:#ab5b35; color:white; border:none; border-radius:10px; padding:9px 18px; font-weight:bold; }
QPushButton:hover { background:#75432b; }
QPushButton#day, QPushButton#today, QPushButton#filled { background:white; color:#733c15; border:1px solid #d9c9a3; border-radius:4px; padding:2px; }
QPushButton#today { border:3px solid #ab5b35; }
QPushButton#filled { background:#d8f0d0; }
QPushButton#day:hover, QPushButton#today:hover, QPushButton#filled:hover { background:#f3e3c3; }
QPushButton#day:disabled { color:#bbb; }
.QFrame#card, QStackedWidget#card, QLabel#card { background:#fffdf5; border:1px solid #d9c9a3; border-radius:12px; padding:8px; }
QPushButton#link { background:transparent; color:#ab5b35; padding:3px; }
QPushButton#green { background:#5f7f3f; }
QPushButton#level { background:#f3e3c3; color:#733c15; }
QPushButton#level:checked { background:#ab5b35; color:white; }
QFrame#side { background:#f3e3c3; border-radius:12px; }
QFrame#side QLabel { background:transparent; }
"""

class MainWindow(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.menu = MainMenu(self)
        self.login = LoginScreen(self)
        self.calendar = CalendarScreen(self)
        self.input = InputScreen(self)
        self.history = HistoryScreen(self)
        for w in (self.menu, self.login, self.calendar, self.input, self.history):
            self.addWidget(w)
        self.resize(1100, 700)
        self.setWindowTitle("Good Deeds Tracker")
        self.setStyleSheet(STYLE)

    def open_calendar(self, username):
        self.username = username
        self.calendar.load(username)
        self.setCurrentWidget(self.calendar)

    def show_calendar(self):
        self.calendar.refresh()
        self.setCurrentWidget(self.calendar)

    def open_date(self, date):
        if date.toString("yyyy-MM-dd") in db.get_user(self.username)["entries"]:
            self.history.setup(self.username, date)
            self.setCurrentWidget(self.history)
        else:
            self.edit_date(date)

    def edit_date(self, date):
        self.input.setup(self.username, date)
        self.setCurrentWidget(self.input)

    def logout(self):
        self.username = None
        self.setCurrentWidget(self.login)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
