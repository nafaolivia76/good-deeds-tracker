from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PyQt5.QtCore import Qt
import data_manager_v3 as db
from input_screen_v3 import CATEGORIES, long_date

class HistoryScreen(QWidget):
    def __init__(self, stack):
        super().__init__()
        layout = QVBoxLayout(self)
        top = QHBoxLayout()
        back, edit = QPushButton("← Kalender"), QPushButton("✎ Edit Kebaikan")
        back.clicked.connect(lambda: stack.show_calendar())
        edit.clicked.connect(lambda: stack.edit_date(self.date))
        self.header = QLabel(objectName="title")
        for w in (back, self.header):
            top.addWidget(w)
        top.addStretch()
        top.addWidget(edit)
        layout.addLayout(top)
        row = QHBoxLayout()
        self.stats = [QLabel(objectName="card", alignment=Qt.AlignCenter) for _ in range(5)]
        for s in self.stats:
            row.addWidget(s)
        layout.addLayout(row)
        self.lists = [QLabel(objectName="card", wordWrap=True, textFormat=Qt.PlainText) for _ in range(4)]
        for w in self.lists:
            layout.addWidget(w)
        layout.addStretch()

    def setup(self, username, date):
        self.date = date
        entry = db.get_user(username)["entries"][date.toString("yyyy-MM-dd")]
        groups = [[t for t in g if t.strip()] for g in entry["items"]]
        self.header.setText(f"Riwayat Harian · {long_date(date)}")
        counts = [sum(map(len, groups))] + [len(g) for g in groups] + [db.points(entry)]
        names = ("Total Kebaikan", "Diri Sendiri", "Orang Lain", "Lingkungan", "Poin Hari Ini ⭐")
        for label, name, n in zip(self.stats, names, counts):
            label.setText(f"{name}\n{n}")
        for label, title, group in zip(self.lists, CATEGORIES, groups):
            label.setText("\n".join([f"{title} ({len(group)})"] + ["  • " + t for t in group]))
        self.lists[3].setText("Catatan: " + (entry.get("note") or "-"))
