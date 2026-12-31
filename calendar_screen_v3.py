import calendar, os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QDialog, QLineEdit, QFormLayout, QFileDialog, QMessageBox, QFrame, QSizePolicy)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QPixmap, QPainter, QPainterPath
import data_manager_v3 as db

MONTHS = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()

def round_photo(path, size=96):
    out = QPixmap(size, size)
    out.fill(Qt.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.Antialiasing)
    circle = QPainterPath()
    circle.addEllipse(0, 0, size, size)
    p.setClipPath(circle)
    src = QPixmap(path) if os.path.isfile(path) else QPixmap()
    if src.isNull():
        p.fillRect(out.rect(), Qt.lightGray)
        p.drawText(out.rect(), Qt.AlignCenter, "Foto")
    else:
        p.drawPixmap(0, 0, src.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))
    p.end()
    return out

class SettingsDialog(QDialog):
    def __init__(self, username, parent, profile):
        super().__init__(parent)
        self.username = username
        user = db.get_user(username)
        self.setWindowTitle("Profil Saya" if profile else "Settings")
        form = QFormLayout(self)
        self.name = QLineEdit(user["name"])
        self.old, self.new = QLineEdit(), QLineEdit()
        self.old.setEchoMode(QLineEdit.Password)
        self.new.setEchoMode(QLineEdit.Password)
        photo = QPushButton("Pilih foto profil")
        photo.clicked.connect(self.pick_photo)
        save_name = QPushButton("Simpan nama")
        save_name.clicked.connect(self.save_name)
        save_pw = QPushButton("Ganti password")
        save_pw.clicked.connect(self.save_password)
        form.addRow("Email terdaftar", QLabel(user["email"]))
        if profile:
            form.addRow(photo)
            form.addRow("Nama", self.name)
            form.addRow(save_name)
        else:
            form.addRow("Password lama", self.old)
            form.addRow("Password baru", self.new)
            form.addRow(save_pw)

    def pick_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, "Pilih foto", "", "Gambar (*.png *.jpg *.jpeg)")
        if path:
            db.set_photo(self.username, path)
            QMessageBox.information(self, "Foto", "Foto profil tersimpan.")

    def save_name(self):
        if self.name.text().strip():
            db.set_name(self.username, self.name.text().strip())
            QMessageBox.information(self, "Nama", "Nama tersimpan.")

    def save_password(self):
        error = db.change_password(self.username, self.old.text(), self.new.text())
        QMessageBox.information(self, "Password", error or "Password berhasil diganti.")
        if not error:
            self.old.clear()
            self.new.clear()

class CalendarScreen(QWidget):
    def __init__(self, stack):
        super().__init__()
        self.stack = stack
        root = QHBoxLayout(self)

        side = QFrame(objectName="side")
        side.setFixedWidth(220)
        s = QVBoxLayout(side)
        self.photo, self.name, self.handle, self.stats = [QLabel(alignment=Qt.AlignCenter) for _ in range(4)]
        self.name.setWordWrap(True)
        for w in (self.photo, self.name, self.handle, self.stats):
            s.addWidget(w)
        s.addStretch()
        for text, action in (("📅 Kalender", self.now), ("✅ Tracker", self.today), ("👤 Profil Saya", lambda: self.settings(True)), ("⚙ Settings", lambda: self.settings(False)), ("↪ Logout", stack.logout)):
            b = QPushButton(text)
            b.clicked.connect(lambda _, a=action: a())
            s.addWidget(b)
        root.addWidget(side)

        main = QVBoxLayout()
        nav = QHBoxLayout()
        self.month_label = QLabel(objectName="title")
        nav.addWidget(self.month_label)
        nav.addStretch()
        for text, step in (("‹", -1), ("›", 1)):
            b = QPushButton(text)
            b.clicked.connect(lambda _, n=step: self.move_month(n))
            nav.addWidget(b)
        main.addLayout(nav)
        self.grid = QGridLayout()
        self.grid.setSpacing(3)
        main.addLayout(self.grid, 1)
        main.addWidget(QLabel("🟢 Sudah diisi    🟠 Sebagian    ⚪ Belum diisi", alignment=Qt.AlignCenter))
        root.addLayout(main, 1)
        self.summary = QLabel(objectName="card", alignment=Qt.AlignTop)
        self.summary.setFixedWidth(190)
        root.addWidget(self.summary)

    def load(self, username):
        self.username = username
        self.month = QDate.currentDate()
        self.refresh()

    def refresh(self):
        user = db.get_user(self.username)
        entries = user["entries"]
        path = os.path.join(db.BASE, user["photo"]) if user["photo"] else ""
        self.photo.setPixmap(round_photo(path))
        self.name.setText(user["name"])
        self.handle.setText("@" + self.username)
        self.stats.setText(f"⭐ {sum(map(db.points, entries.values()))} Poin")
        while self.grid.count():
            self.grid.takeAt(0).widget().deleteLater()
        year, month = self.month.year(), self.month.month()
        self.month_label.setText(f"{MONTHS[month-1]} {year}")
        for col, day in enumerate("Sen Sel Rab Kam Jum Sab Min".split()):
            self.grid.addWidget(QLabel(day, alignment=Qt.AlignCenter), 0, col)
        today = QDate.currentDate()
        prefix = self.month.toString("yyyy-MM")
        month_entries = [e for k, e in entries.items() if k.startswith(prefix)]
        total = sum(map(db.points, month_entries))
        day_check = today if today.toString(Qt.ISODate) in entries else today.addDays(-1)
        streak = 0
        while day_check.addDays(-streak).toString(Qt.ISODate) in entries:
            streak += 1
        self.summary.setText(f"Ringkasan Bulan Ini\n\nTotal Kebaikan\n{total // 10}\n\nHari Aktif\n{len(month_entries)}\n\nStreak\n{streak} hari\n\nPoin Bulan Ini\n{total} ⭐")
        for row, week in enumerate(calendar.monthcalendar(year, month), 1):
            for col, day in enumerate(week):
                if not day:
                    continue
                date = QDate(year, month, day)
                entry = entries.get(date.toString(Qt.ISODate))
                b = QPushButton(str(day) + ("\n" + ("🟢" if db.points(entry) >= entry["level"] * 30 else "🟠") if entry else ""))
                b.setObjectName("filled" if entry else "today" if date == today else "day")
                b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                b.setEnabled(date <= today)
                b.clicked.connect(lambda _, d=date: self.stack.open_date(d))
                self.grid.addWidget(b, row, col)

    def move_month(self, step):
        self.month = self.month.addMonths(step)
        self.refresh()

    def now(self):
        self.month = QDate.currentDate()
        self.refresh()

    def today(self):
        self.stack.open_date(QDate.currentDate())

    def settings(self, profile):
        SettingsDialog(self.username, self, profile).exec_()
        self.refresh()
