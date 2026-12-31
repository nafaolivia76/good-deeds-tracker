import hashlib, json, os, secrets, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(BASE, "users.json")

def load_data():
    if not os.path.exists(FILE):
        return {}
    with open(FILE, encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()

def _set_password(user, password):
    user["salt"] = secrets.token_hex(16)
    user["hash"] = _hash(password, user["salt"])

def register(name, username, email, password):
    """Kembalikan pesan error, atau None kalau berhasil."""
    data = load_data()
    username, email = username.strip().lower(), email.strip().lower()
    if not name.strip():
        return "Nama belum diisi."
    if not (3 <= len(username) <= 20 and username.replace("_", "").isalnum()):
        return "Username 3-20 karakter: huruf, angka, atau _."
    if "@" not in email or "." not in email.split("@")[-1]:
        return "Format email belum benar."
    if len(password) < 6:
        return "Password minimal 6 karakter."
    if username in data:
        return "Username sudah dipakai, coba yang lain."
    if any(u["email"] == email for u in data.values()):
        return "Email sudah terdaftar."
    user = {"name": name.strip(), "email": email, "photo": "", "entries": {}}
    _set_password(user, password)
    data[username] = user
    save_data(data)

def check_login(username, password):
    user = load_data().get(username.strip().lower())
    return bool(user) and _hash(password, user["salt"]) == user["hash"]

def get_user(username):
    return load_data()[username]

def change_password(username, old, new):
    if not check_login(username, old):
        return "Password lama salah."
    if len(new) < 6:
        return "Password baru minimal 6 karakter."
    data = load_data()
    _set_password(data[username], new)
    save_data(data)

def set_name(username, name):
    data = load_data()
    data[username]["name"] = name
    save_data(data)

def set_photo(username, source):
    os.makedirs(os.path.join(BASE, "photos"), exist_ok=True)
    rel = os.path.join("photos", username + os.path.splitext(source)[1].lower())
    target = os.path.join(BASE, rel)
    if os.path.abspath(source) != target:
        shutil.copyfile(source, target)
    data = load_data()
    data[username]["photo"] = rel
    save_data(data)

def save_entry(username, date, level, items):
    data = load_data()
    data[username]["entries"][date] = {"level": level, "items": items}
    save_data(data)

def points(entry):
    return 10 * sum(1 for group in entry["items"] for t in group if t.strip())

def find_username(text):
    """Login bisa pakai username atau email."""
    text = text.strip().lower()
    return next((k for k, u in load_data().items() if text in (k, u["email"])), None)

def reset_password(username, email, new):
    data = load_data()
    user = data.get(username.strip().lower())
    if not user or user["email"] != email.strip().lower():
        return "Username dan email tidak cocok."
    if len(new) < 6:
        return "Password baru minimal 6 karakter."
    _set_password(user, new)
    save_data(data)

def set_note(username, date, note):
    data = load_data()
    data[username]["entries"][date]["note"] = note
    save_data(data)
