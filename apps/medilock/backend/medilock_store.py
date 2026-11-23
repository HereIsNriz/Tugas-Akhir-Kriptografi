"""Storage, authentication and audit for the local MediLock dashboard."""
from contextlib import closing, contextmanager
from datetime import date, datetime
from io import BytesIO
from pathlib import Path
import json
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import threading

from PIL import Image
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

import medilock_core as core
from medilock_faces import capture, face_auth

LIMIT = 5 * 1024 * 1024
MAGIC = b"MLF1"
KEYS = threading.Lock()
OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def append_block(db, data, owner):
    last = db.execute("SELECT idx, hash FROM blocks ORDER BY idx DESC LIMIT 1").fetchone()
    idx, prev = (last[0] + 1, last[1]) if last else (0, "0")
    ts = timestamp()
    nonce = 0
    while True:
        value = core.hitung_hash(idx, ts, data, prev, nonce)
        if value.startswith(core.DIFFICULTY):
            break
        nonce += 1
    db.execute("INSERT INTO blocks VALUES(?,?,?,?,?,?,?)", (idx, ts, data, prev, nonce, value, owner))


class Store:
    def __init__(self, path=core.DB_FILE):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connection(self, write=False):
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def migrate(self):
        with self.connection(write=True) as db:
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "records" in tables and "generation" not in {
                row[1] for row in db.execute("PRAGMA table_info(users)")
            }:
                backup = self.path.with_suffix(".pre-upgrade.db")
                if not backup.exists():
                    with closing(sqlite3.connect(backup)) as target, closing(sqlite3.connect(self.path)) as source:
                        source.backup(target)
            db.execute("""CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE,
                salt TEXT, hash TEXT, dibuat TEXT)""")
            db.execute("""CREATE TABLE IF NOT EXISTS patients(
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id),
                name_enc TEXT NOT NULL, UNIQUE(id, user_id))""")
            db.execute("""CREATE TABLE IF NOT EXISTS records(
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, tanggal TEXT,
                kategori TEXT, pasien_enc TEXT, catatan_enc TEXT)""")
            if "patient_id" not in {row[1] for row in db.execute("PRAGMA table_info(records)")}:
                db.execute("ALTER TABLE records ADD COLUMN patient_id INTEGER REFERENCES patients(id)")
            db.execute("""CREATE TABLE IF NOT EXISTS blocks(
                idx INTEGER PRIMARY KEY, ts TEXT, data TEXT,
                prev_hash TEXT, nonce INTEGER, hash TEXT, user_id INTEGER)""")
            db.execute("""CREATE TABLE IF NOT EXISTS attachments(
                id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL, kind TEXT NOT NULL, filename TEXT NOT NULL,
                mime TEXT NOT NULL, ciphertext BLOB NOT NULL, hidden INTEGER NOT NULL,
                FOREIGN KEY(patient_id, user_id) REFERENCES patients(id, user_id))""")
            additions = {
                "users": {"role": "TEXT NOT NULL DEFAULT 'medic'", "active": "INTEGER DEFAULT 1",
                          "generation": "INTEGER DEFAULT 0", "wrapped_secret": "BLOB",
                          "notifications": "INTEGER DEFAULT 1", "face_profile": "TEXT"},
                "patients": {"birth_enc": "TEXT", "sex_enc": "TEXT", "created_at": "TEXT"},
                "attachments": {"size": "INTEGER", "created_at": "TEXT"},
            }
            for table, columns in additions.items():
                existing = {row[1] for row in db.execute(f"PRAGMA table_info({table})")}
                for name, spec in columns.items():
                    if name not in existing:
                        db.execute(f"ALTER TABLE {table} ADD COLUMN {name} {spec}")
            db.execute("""CREATE TABLE IF NOT EXISTS revisions(
                id INTEGER PRIMARY KEY, record_id INTEGER REFERENCES records(id),
                user_id INTEGER REFERENCES users(id), ts TEXT NOT NULL, note_enc TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS events(
                id INTEGER PRIMARY KEY, user_id INTEGER, ts TEXT NOT NULL,
                action TEXT NOT NULL, target INTEGER)""")
            if not db.execute("SELECT 1 FROM blocks LIMIT 1").fetchone():
                append_block(db, "Genesis Block - MediLock", 0)

    def key(self, username):
        if not re.fullmatch(r"[a-z0-9_]{3,20}", username):
            raise ValueError("Username tidak valid.")
        path = self.path.parent / f"hybrid_{username}.pem"
        with KEYS:
            if not path.exists():
                key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
                temp = path.with_suffix(".tmp")
                try:
                    temp.write_bytes(key.private_bytes(serialization.Encoding.PEM,
                                                       serialization.PrivateFormat.PKCS8,
                                                       serialization.NoEncryption()))
                    os.replace(temp, path)
                finally:
                    temp.unlink(missing_ok=True)
            return serialization.load_pem_private_key(path.read_bytes(), password=None)

    @staticmethod
    def require_dongle():
        if not core.cek_dongle():
            raise ValueError("Pasang flashdisk yang berisi license.key.")

    @staticmethod
    def check_registration(db, username, first_admin):
        if db.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
            raise ValueError("Username sudah dipakai.")
        if first_admin and db.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():
            raise ValueError("Administrator awal sudah ada.")

    def prepare_registration(self, username, password, *, first_admin=False):
        self.require_dongle()
        if not re.fullmatch(r"[a-z0-9_]{3,20}", username) or len(password) < 6:
            raise ValueError("Username 3-20 karakter (huruf, angka, underscore), password minimal 6 karakter.")
        with self.connection() as db:
            self.check_registration(db, username, first_admin)
        salt = secrets.token_bytes(16)
        return salt.hex(), core.hash_password(password, salt)

    def create_account(self, username, credentials, samples, *, first_admin=False):
        profile = face_auth.encode_profile(samples)
        with self.connection(write=True) as db:
            self.insert_account(db, username, credentials, profile, first_admin=first_admin)

    def insert_account(self, db, username, credentials, profile, *, first_admin=False):
        self.check_registration(db, username, first_admin)
        self.require_dongle()
        db.execute("""INSERT INTO users(username,salt,hash,dibuat,role,face_profile)
                      VALUES(?,?,?,?,?,?)""",
                   (username, *credentials, timestamp(), "admin" if first_admin else "medic", profile))

    def register(self, username, password, *, first_admin=False):
        credentials = self.prepare_registration(username, password, first_admin=first_admin)
        samples = capture(core.cek_dongle)
        if samples is False:
            self.require_dongle()
            raise ValueError("Perekaman wajah gagal atau dibatalkan.")
        self.create_account(username, credentials, samples, first_admin=first_admin)

    def check_credentials(self, username, password):
        self.require_dongle()
        with self.connection() as db:
            user = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if not user or not user["active"] or not hmac.compare_digest(
            core.hash_password(password, bytes.fromhex(user["salt"])), user["hash"]
        ):
            raise ValueError("Username atau password salah.")
        return user

    def templates(self, user):
        try:
            if user["face_profile"] is not None:
                return face_auth.decode_profile(user["face_profile"])
        except face_auth.FaceAuthError:
            pass
        raise ValueError("Profil wajah perlu direkam ulang. Jalankan "
                         "python apps/medilock/backend/reenroll_face.py nama_akun di laptop server.")

    def confirm_account(self, db, owner, generation):
        self.require_dongle()
        row = db.execute("SELECT * FROM users WHERE id=?", (owner,)).fetchone()
        if not row or not row["active"] or row["generation"] != generation:
            raise ValueError("Status akun berubah. Masuk kembali.")
        return row

    def login(self, username, password):
        user = self.check_credentials(username, password)
        if not capture(core.cek_dongle, self.templates(user)):
            self.require_dongle()
            raise ValueError("Verifikasi wajah gagal.")
        with self.connection() as db:
            return self.confirm_account(db, user["id"], user["generation"])

    def reenroll(self, username, password):
        user = self.check_credentials(username, password)
        samples = capture(core.cek_dongle)
        if samples is False:
            self.require_dongle()
            raise ValueError("Perekaman wajah gagal atau dibatalkan.")
        profile = face_auth.encode_profile(samples)
        with self.connection(write=True) as db:
            self.confirm_account(db, user["id"], user["generation"])
            db.execute("UPDATE users SET face_profile=?, generation=generation+1 WHERE id=?",
                       (profile, user["id"]))
            event(db, user["id"], "Profil wajah direkam ulang")


def wrapping_key(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), b"MediLock/wrap/v1" + salt, 200_000)


def data_secret(row, password):
    blob = row["wrapped_secret"]
    if blob is None:
        return password
    if blob[:1] != b"1":
        raise ValueError("Versi kunci tidak didukung.")
    key = wrapping_key(password, bytes.fromhex(row["salt"]))
    return AESGCM(key).decrypt(blob[1:13], blob[13:], row["username"].encode()).decode()


def event(db, owner, action, target=None):
    ts = timestamp()
    eid = db.execute("INSERT INTO events(user_id,ts,action,target) VALUES(?,?,?,?)",
                     (owner, ts, action, target)).lastrowid
    fingerprint = core.sha256(json.dumps([owner, ts, action, target]))
    append_block(db, f"event:{eid}:{fingerprint}", owner or 0)


class PatientAccess:
    def __init__(self, store, owner, username, password):
        self.store, self.owner, self.username, self.password = store, owner, username, password

    @contextmanager
    def connection(self, write=False):
        self.store.require_dongle()
        with self.store.connection(write) as db:
            yield db

    def encrypt(self, value):
        return core.super_encrypt(value, self.password)

    def decrypt(self, value):
        return core.super_decrypt(value, self.password)

    def patient_row(self, db, patient):
        row = db.execute("SELECT * FROM patients WHERE id=? AND user_id=?",
                         (patient, self.owner)).fetchone()
        if not row:
            raise ValueError("Pasien tidak ditemukan.")
        return row

    def insert_patient(self, db, name):
        if not name.strip():
            raise ValueError("Nama pasien wajib diisi.")
        return db.execute("INSERT INTO patients(user_id,name_enc,created_at) VALUES(?,?,?)",
                          (self.owner, self.encrypt(name.strip()), timestamp())).lastrowid

    def add_patient(self, name):
        with self.connection(write=True) as db:
            return self.insert_patient(db, name)

    def patient_details(self, patient=None):
        with self.connection() as db:
            rows = ([self.patient_row(db, patient)] if patient is not None else
                    db.execute("SELECT * FROM patients WHERE user_id=? ORDER BY id DESC", (self.owner,)))
            return [{"id": row["id"], "name": self.decrypt(row["name_enc"]),
                     "birth": self.decrypt(row["birth_enc"]) if row["birth_enc"] else "",
                     "sex": self.decrypt(row["sex_enc"]) if row["sex_enc"] else ""}
                    for row in rows]

    def save_patient(self, name, birth, sex, patient=None):
        if not name.strip() or sex not in ("", "Laki-laki", "Perempuan"):
            raise ValueError("Identitas pasien tidak valid.")
        if birth and date.fromisoformat(birth) > date.today():
            raise ValueError("Tanggal lahir tidak boleh di masa depan.")
        with self.connection(write=True) as db:
            if patient is None:
                patient = self.insert_patient(db, name)
                action = "Pasien ditambahkan"
            else:
                self.patient_row(db, patient)
                action = "Pasien diperbarui"
            db.execute("UPDATE patients SET name_enc=?,birth_enc=?,sex_enc=? WHERE id=?",
                       (self.encrypt(name.strip()), self.encrypt(birth) if birth else None,
                        self.encrypt(sex) if sex else None, patient))
            event(db, self.owner, action, patient)
            return patient

    def add_revision(self, patient, record, note):
        if not note.strip():
            raise ValueError("Isi revisi wajib diisi.")
        with self.connection(write=True) as db:
            row = db.execute("SELECT 1 FROM records WHERE id=? AND user_id=? AND patient_id=?",
                             (record, self.owner, patient)).fetchone()
            if not row:
                raise ValueError("Pemeriksaan tidak ditemukan.")
            values = [record, timestamp(), self.encrypt(note.strip())]
            rid = db.execute("INSERT INTO revisions(record_id,ts,note_enc,user_id) VALUES(?,?,?,?)",
                             (*values, self.owner)).lastrowid
            append_block(db, f"revision:{rid}:{core.sha256(json.dumps(values))}", self.owner)
            event(db, self.owner, "Pemeriksaan direvisi", record)

    def patients(self):
        with self.connection() as db:
            return {row["id"]: self.decrypt(row["name_enc"]) for row in db.execute(
                "SELECT * FROM patients WHERE user_id=? ORDER BY id DESC", (self.owner,))}

    def overview(self, start="", end=""):
        filters = {"owner": self.owner, "start": start, "end": end}
        with self.connection() as db:
            counts = db.execute(
                """SELECT
                   (SELECT COUNT(*) FROM patients WHERE user_id=:owner AND
                     (:start='' OR date(created_at)>=:start) AND (:end='' OR date(created_at)<=:end)) AS patients,
                   (SELECT COUNT(*) FROM records WHERE user_id=:owner AND
                     (:start='' OR date(tanggal)>=:start) AND (:end='' OR date(tanggal)<=:end)) AS records,
                   (SELECT COUNT(*) FROM attachments WHERE user_id=:owner AND kind='document' AND
                     (:start='' OR date(created_at)>=:start) AND (:end='' OR date(created_at)<=:end)) AS documents,
                   (SELECT COUNT(*) FROM attachments WHERE user_id=:owner AND kind='image' AND
                     (:start='' OR date(created_at)>=:start) AND (:end='' OR date(created_at)<=:end)) AS images""",
                filters).fetchone()
            recent = db.execute(
                """SELECT r.id, p.id AS patient_id, r.tanggal, r.kategori,
                          COALESCE(p.name_enc, r.pasien_enc) AS name_enc
                   FROM records r LEFT JOIN patients p ON p.id=r.patient_id AND p.user_id=r.user_id
                   WHERE r.user_id=:owner AND (:start='' OR date(r.tanggal)>=:start)
                   AND (:end='' OR date(r.tanggal)<=:end)
                   ORDER BY r.tanggal DESC, r.id DESC LIMIT 5""", filters)
            months = db.execute(
                """SELECT strftime('%Y-%m',tanggal) AS month, COUNT(*) FROM records
                   WHERE user_id=:owner AND date(tanggal) IS NOT NULL
                   AND (:start='' OR date(tanggal)>=:start) AND (:end='' OR date(tanggal)<=:end)
                   GROUP BY month ORDER BY month DESC LIMIT 12""", filters).fetchall()
            return {
                "counts": dict(counts) | {"files": counts["documents"] + counts["images"]},
                "months": dict(reversed(months)),
                "recent": [{"id": row["id"], "patient": row["patient_id"],
                            "date": row["tanggal"], "category": row["kategori"],
                            "name": self.decrypt(row["name_enc"])} for row in recent],
            }

    def records(self, patient=None):
        with self.connection() as db:
            if patient is not None:
                self.patient_row(db, patient)
            return db.execute("SELECT * FROM records WHERE user_id=? AND patient_id IS ? ORDER BY id DESC",
                              (self.owner, patient)).fetchall()

    def add_record(self, patient, category, note, date=None):
        if category not in core.KATEGORI or not note.strip():
            raise ValueError("Kategori dan isi pemeriksaan wajib diisi.")
        with self.connection(write=True) as db:
            name_enc = self.patient_row(db, patient)["name_enc"]
            note_enc = self.encrypt(note.strip())
            rid = db.execute("""INSERT INTO records(user_id,tanggal,kategori,pasien_enc,catatan_enc,patient_id)
                                VALUES(?,?,?,?,?,?)""",
                             (self.owner, date or timestamp(), category, name_enc, note_enc, patient)).lastrowid
            append_block(db, f"record:{rid}:{core.sha256(category + name_enc + note_enc)}", self.owner)

    def link(self, record, patient=None, name=""):
        with self.connection(write=True) as db:
            if patient is None:
                patient = self.insert_patient(db, name)
            self.patient_row(db, patient)
            updated = db.execute("UPDATE records SET patient_id=? WHERE id=? AND user_id=? AND patient_id IS NULL",
                                 (patient, record, self.owner))
            if updated.rowcount == 1:
                event(db, self.owner, "Catatan lama ditautkan", record)
            if updated.rowcount != 1:
                raise ValueError("Catatan lama tidak ditemukan.")

    def save_attachment(self, patient, kind, filename, mime, data, note=""):
        if not data or len(data) > LIMIT or kind not in ("document", "image"):
            raise ValueError("Berkas wajib diisi dan maksimal 5 MB.")
        filename = filename.replace(chr(92), "/").rsplit("/", 1)[-1]
        originals = []
        hidden = kind == "image" and bool(note.strip())
        if kind == "image":
            with Image.open(BytesIO(data)) as image:
                if image.format not in ("PNG", "JPEG", "BMP") or image.width * image.height > 16_000_000:
                    raise ValueError("Gunakan PNG, JPEG, atau BMP dengan maksimal 16 juta piksel.")
                mime = Image.MIME[image.format]
                image.verify()
            if hidden:
                originals.append((data, filename, mime, False))
                output = BytesIO()
                core.stego_embed(BytesIO(data), output, self.encrypt(note.strip()).encode())
                data, filename, mime = output.getvalue(), Path(filename).stem + "-stego.png", "image/png"
        with self.connection() as db:
            self.patient_row(db, patient)
        public_key = self.store.key(self.username).public_key()
        with self.connection(write=True) as db:
            self.patient_row(db, patient)
            for content, name, media, has_note in [*originals, (data, filename, mime, hidden)]:
                key = AESGCM.generate_key(bit_length=256)
                nonce = secrets.token_bytes(12)
                envelope = MAGIC + public_key.encrypt(key, OAEP) + nonce + AESGCM(key).encrypt(nonce, content, MAGIC)
                aid = db.execute("""INSERT INTO attachments(patient_id,user_id,kind,filename,mime,ciphertext,hidden,size,created_at)
                                    VALUES(?,?,?,?,?,?,?,?,?)""",
                                 (patient, self.owner, kind, name, media, envelope, has_note, len(content), timestamp())).lastrowid
                append_block(db, f"attachment-v1:{aid}:{digest(envelope)}", self.owner)

    def attachments(self, patient, kind):
        with self.connection() as db:
            self.patient_row(db, patient)
            return db.execute("""SELECT id,filename,mime,hidden,size,created_at FROM attachments
                                 WHERE patient_id=? AND user_id=? AND kind=? ORDER BY id DESC""",
                              (patient, self.owner, kind)).fetchall()

    def open_envelope(self, blob):
        if blob.startswith(MAGIC) and len(blob) >= 288:
            key = self.store.key(self.username).decrypt(blob[4:260], OAEP)
            return AESGCM(key).decrypt(blob[260:272], blob[272:], MAGIC)
        raise ValueError("Format berkas terenkripsi tidak valid.")

    def attachment(self, aid, encrypted=False):
        with self.connection() as db:
            row = db.execute("SELECT ciphertext FROM attachments WHERE id=? AND user_id=?",
                             (aid, self.owner)).fetchone()
            if not row:
                raise ValueError("Berkas tidak ditemukan.")
            blob = row[0]
        return blob if encrypted else self.open_envelope(blob)

    def hidden_note(self, data):
        self.store.require_dongle()
        with Image.open(BytesIO(data)) as image:
            if image.format != "PNG" or image.width * image.height > 16_000_000:
                raise ValueError("PNG tidak valid atau dimensinya terlalu besar.")
        return self.decrypt(core.stego_extract(BytesIO(data)).decode())

    def audit(self):
        with self.connection() as db:
            return db.execute("SELECT * FROM blocks WHERE user_id=? ORDER BY idx DESC", (self.owner,)).fetchall()

    def chain_result(self):
        with self.connection() as db:
            previous = "0"
            for expected, block in enumerate(db.execute("SELECT * FROM blocks ORDER BY idx")):
                idx, ts, data, prev, nonce, value, owner = tuple(block)
                if (idx != expected or prev != previous or not value.startswith(core.DIFFICULTY)
                        or value != core.hitung_hash(idx, ts, data, prev, nonce)):
                    return {"valid": False, "block": idx, "checked": timestamp()}
                previous = value
                if data.startswith("record:"):
                    _, rid, expected_hash = data.split(":", 2)
                    row = db.execute("""SELECT kategori,pasien_enc,catatan_enc FROM records
                                        WHERE id=? AND user_id=?""", (rid, owner)).fetchone()
                    if row is None or core.sha256("".join(row)) != expected_hash:
                        return {"valid": False, "block": idx, "checked": timestamp()}
                if data.startswith("event:"):
                    _, eid, expected_hash = data.split(":", 2)
                    row = db.execute("SELECT user_id,ts,action,target FROM events WHERE id=?", (eid,)).fetchone()
                    if row is None or (row[0] or 0) != owner or core.sha256(json.dumps(list(row))) != expected_hash:
                        return {"valid": False, "block": idx, "checked": timestamp()}
                if data.startswith("revision:"):
                    _, rid, expected_hash = data.split(":", 2)
                    row = db.execute("SELECT record_id,ts,note_enc FROM revisions WHERE id=? AND user_id=?", (rid,owner)).fetchone()
                    if row is None or core.sha256(json.dumps(list(row))) != expected_hash:
                        return {"valid": False, "block": idx, "checked": timestamp()}
                if data.startswith("attachment-v1:"):
                    _, aid, expected_hash = data.split(":", 2)
                    row = db.execute("SELECT ciphertext FROM attachments WHERE id=? AND user_id=?",
                                     (aid, owner)).fetchone()
                    if row is None or digest(row[0]) != expected_hash:
                        return {"valid": False, "block": idx, "checked": timestamp()}
            return {"valid": previous != "0", "block": None, "checked": timestamp()}

    def verify_chain(self):
        return self.chain_result()["valid"]

    def verify_document(self, blob):
        if len(blob) > LIMIT * 2:
            raise ValueError("Ukuran berkas terenkripsi melebihi batas.")
        value = digest(blob)
        for block in self.audit():
            data = block["data"]
            if data.startswith(("file:", "attachment-v1:")) and data.rsplit(":", 1)[-1] == value:
                return True
        return False

    def open_document(self, blob):
        if not self.verify_document(blob):
            raise ValueError("Hash tidak ditemukan di audit akun ini.")
        if blob.startswith(b"RSAF"):
            import json
            path = self.store.path.parent / f"rsa_{self.username}.json"
            return core.rsa_decrypt_bytes(blob, json.loads(path.read_text()))
        return self.open_envelope(blob)

