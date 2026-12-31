from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QFrame, QMessageBox
import data_manager_v3 as db
from calendar_screen_v3 import MONTHS

CATEGORIES = ["💙 Kebaikan untuk Diri Sendiri", "🤝 Kebaikan untuk Orang Lain", "🌱 Kebaikan untuk Lingkungan"]

def long_date(d):
    return f"{d.day()} {MONTHS[d.month()-1]} {d.year()}"

class InputScreen(QWidget):
    def __init__(self, stack):
        super().__init__()
        self.stack = stack
        layout = QVBoxLayout(self)
        self.header = QLabel(objectName="title")
        layout.addWidget(self.header)
        levels = QHBoxLayout()
        levels.addWidget(QLabel("Level Tracker"))
        self.levels = {}
        for n in (1, 3, 5):
            b = self.levels[n] = QPushButton(f"{n} Kebaikan", objectName="level", checkable=True)
            b.clicked.connect(lambda _, n=n: self.set_level(n))
            levels.addWidget(b)
        levels.addStretch()
        layout.addLayout(levels)
        columns = QHBoxLayout()
        self.inputs = []
        for title in CATEGORIES:
            box = QFrame(objectName="card")
            v = QVBoxLayout(box)
            v.addWidget(QLabel(title))
            edits = [QLineEdit(placeholderText="Tambahkan kebaikan...", clearButtonEnabled=True) for _ in range(5)]
            for e in edits:
                v.addWidget(e)
            v.addStretch()
            self.inputs.append(edits)
            columns.addWidget(box)
        layout.addLayout(columns, 1)
        self.note = QLineEdit(placeholderText="Catatan (opsional)")
        layout.addWidget(self.note)
        buttons = QHBoxLayout()
        for text, action in (("Selesai", self.save), ("Batal", stack.show_calendar)):
            b = QPushButton(text)
            b.clicked.connect(lambda _, a=action: a())
            buttons.addWidget(b)
        layout.addLayout(buttons)
        layout.addWidget(QLabel("ⓘ Setiap kebaikan yang kamu catat bernilai 10 poin."))

    def setup(self, username, date):
        self.username, self.date = username, date
        entry = db.get_user(username)["entries"].get(date.toString("yyyy-MM-dd"), {})
        self.header.setText(f"Isi Good Deeds · {long_date(date)}")
        self.note.setText(entry.get("note", ""))
        for edits, group in zip(self.inputs, entry.get("items", [[], [], []])):
            for i, e in enumerate(edits):
                e.setText(group[i] if i < len(group) else "")
        self.set_level(entry.get("level", 3))

    def set_level(self, n):
        self.level = n
        for k, b in self.levels.items():
            b.setChecked(k == n)
        for edits in self.inputs:
            for i, e in enumerate(edits):
                e.setVisible(i < n)

    def save(self):
        items = [[e.text() for e in edits[:self.level]] for edits in self.inputs]
        if not db.points({"items": items}):
            QMessageBox.information(self, "Good Deeds", "Isi minimal satu kebaikan dulu ya.")
            return
        key = self.date.toString("yyyy-MM-dd")
        db.save_entry(self.username, key, self.level, items)
        db.set_note(self.username, key, self.note.text())
        self.stack.show_calendar()
