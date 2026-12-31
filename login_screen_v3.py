from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QStackedWidget,
    QCheckBox, QFileDialog, QInputDialog, QMessageBox, QFrame)
from PyQt5.QtCore import Qt
import data_manager_v3 as db
from calendar_screen_v3 import round_photo

class LoginScreen(QWidget):
    def __init__(self, stack):
        super().__init__()
        self.stack, self.photo_path = stack, ""
        self.cards = QStackedWidget(objectName="card")
        self.cards.setFixedSize(360, 520)

        login, v = self.card("🌿 Login 🌿", "Selamat datang kembali!")
        self.user = self.field(v, "Username atau Email")
        self.pw = self.field(v, "Password", True)
        show = QCheckBox("Lihat password")
        show.toggled.connect(lambda on: self.pw.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password))
        v.addWidget(show)
        self.button(v, "Login", self.login)
        self.button(v, "Lupa password?", self.forgot, "link")
        self.button(v, "Belum punya akun? Daftar di sini", lambda: self.switch(1), "link")
        self.pw.returnPressed.connect(self.login)

        register, v = self.card("🌿 Register 🌿", "")
        self.preview = QLabel(alignment=Qt.AlignCenter)
        v.addWidget(self.preview)
        self.button(v, "📷 Pilih foto", self.pick, "link")
        self.new = [self.field(v, t, "Password" in t) for t in
                    ("Nama Lengkap", "Username", "Email", "Password", "Konfirmasi Password")]
        self.button(v, "Daftar", self.register, "green")
        self.button(v, "Sudah punya akun? Login di sini", lambda: self.switch(0), "link")

        self.message = QLabel(alignment=Qt.AlignCenter)
        layout = QVBoxLayout(self)
        layout.addStretch()
        layout.addWidget(self.cards, alignment=Qt.AlignHCenter)
        layout.addWidget(self.message)
        layout.addStretch()
        self.clear()

    def card(self, title, subtitle):
        page = QFrame()
        v = QVBoxLayout(page)
        v.addWidget(QLabel(title, objectName="title", alignment=Qt.AlignCenter))
        if subtitle:
            v.addWidget(QLabel(subtitle, alignment=Qt.AlignCenter))
        self.cards.addWidget(page)
        return page, v

    def field(self, layout, hint, secret=False):
        edit = QLineEdit(placeholderText=hint)
        if secret:
            edit.setEchoMode(QLineEdit.Password)
        layout.addWidget(edit)
        return edit

    def button(self, layout, text, action, style=""):
        b = QPushButton(text, objectName=style)
        b.clicked.connect(lambda: action())
        layout.addWidget(b)

    def switch(self, index):
        self.message.clear()
        self.cards.setCurrentIndex(index)

    def clear(self):
        for edit in [self.user, self.pw] + self.new:
            edit.clear()
        self.photo_path = ""
        self.preview.setPixmap(round_photo("", 72))
        self.switch(0)

    def pick(self):
        path, _ = QFileDialog.getOpenFileName(self, "Pilih foto", "", "Gambar (*.png *.jpg *.jpeg)")
        if path:
            self.photo_path = path
            self.preview.setPixmap(round_photo(path, 72))

    def login(self):
        username = db.find_username(self.user.text())
        if username and db.check_login(username, self.pw.text()):
            self.enter(username)
        else:
            self.message.setText("Username/email atau password salah.")

    def register(self):
        name, username, email, pw, confirm = [e.text() for e in self.new]
        error = "Konfirmasi password tidak sama." if pw != confirm else db.register(name, username, email, pw)
        if error:
            self.message.setText(error)
            return
        username = username.strip().lower()
        if self.photo_path:
            db.set_photo(username, self.photo_path)
        self.enter(username)

    def forgot(self):
        answers = []
        for label in ("Username", "Email terdaftar", "Password baru"):
            mode = QLineEdit.Password if "Password" in label else QLineEdit.Normal
            text, ok = QInputDialog.getText(self, "Lupa password", label, mode)
            if not ok:
                return
            answers.append(text)
        QMessageBox.information(self, "Lupa password", db.reset_password(*answers) or "Password berhasil diganti.")

    def enter(self, username):
        self.clear()
        self.stack.open_calendar(username)
