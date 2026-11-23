from contextlib import ExitStack
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from unittest import TestCase
from unittest.mock import patch
import sqlite3

from fastapi.testclient import TestClient
from PIL import Image

import MediLock_Local.medilock_api  # Resolve imports the same way as the compatibility launcher.
from apps.medilock.backend import medilock_api as backend
from medilock_store import PatientAccess, Store

OWNER = [1.0] + [0.0] * 127
OTHER = [0.0, 1.0] + [0.0] * 126
PASSWORD = "sandi-contoh"
CREDENTIALS = {"username": "medic", "password": PASSWORD}


def jpeg(size=(96, 96)):
    stream = BytesIO()
    Image.new("RGB", size).save(stream, format="JPEG")
    return stream.getvalue()


class FaceAPITest(TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        temp = stack.enter_context(TemporaryDirectory())
        self.store = Store(Path(temp) / "medilock.db")
        self.dongle = stack.enter_context(patch.object(backend.core, "cek_dongle", return_value=True))
        self.engine = stack.enter_context(patch.object(backend.face_auth, "FaceEngine")).return_value
        self.engine.feature.return_value = OWNER
        self.now = 100.0
        stack.enter_context(patch.object(backend, "face_time", side_effect=lambda: self.now))
        self.client = stack.enter_context(TestClient(backend.create_app(self.store), headers={"X-MediLock": "1"}))
        self.frame_bytes = jpeg()

    def start(self, action, credentials=CREDENTIALS):
        response = self.client.post(f"/api/{action}", json=credentials)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertNotIn("set-cookie", response.headers)
        return response.json()["verification_id"]

    def frame(self, key, *, content=None, interval=0.34, media_type="image/jpeg"):
        self.now += interval
        return self.client.post("/api/verification/frame", content=self.frame_bytes if content is None else content,
                                headers={"Content-Type": media_type, "X-MediLock-Verification": key})

    def submit_frames(self, key, count):
        for index in range(count):
            response = self.frame(key)
            self.assertEqual(response.status_code, 200, response.text)
            if index < count - 1:
                self.assertFalse(response.json()["done"])
            self.assertNotIn("score", response.json())
        return response

    def account_row(self):
        with self.store.connection() as db:
            return db.execute("SELECT * FROM users WHERE username='medic'").fetchone()

    def register_account(self):
        self.assertTrue(self.submit_frames(self.start("register"), 12).json()["done"])

    def test_registration_and_owner_login_issue_session_only_at_completion(self):
        key = self.start("register")
        self.assertEqual(self.submit_frames(key, 11).json()["count"], 11)
        self.assertIsNone(self.account_row())
        self.assertTrue(self.frame(key).json()["done"])
        self.assertEqual(len(self.store.templates(self.account_row())), 12)
        self.assertEqual(self.frame(key).status_code, 410)
        self.assertEqual(self.client.get("/api/me").status_code, 401)

        key = self.start("login")
        self.assertEqual(self.submit_frames(key, 7).json()["count"], 7)
        self.assertEqual(self.client.get("/api/me").status_code, 401)
        response = self.frame(key)
        self.assertEqual(response.json(), {"done": True, "user": {"username": "medic", "role": "medic"}})
        self.assertIn("HttpOnly", response.headers["set-cookie"])
        self.assertEqual(self.client.get("/api/me").status_code, 200)
        self.assertEqual(self.frame(key).status_code, 410)

    def test_correct_password_with_other_face_never_creates_session(self):
        self.register_account()
        key = self.start("login")
        self.assertEqual(self.submit_frames(key, 3).json()["count"], 3)
        self.engine.feature.return_value = OTHER
        response = self.frame(key)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)
        response = self.frame(key)
        self.assertEqual(response.json()["count"], 0)
        response = self.frame(key)
        self.assertEqual(response.status_code, 422)
        self.assertIn("Wajah tidak cocok", response.json()["detail"])
        self.assertEqual(self.client.get("/api/me").status_code, 401)
        self.assertEqual(self.frame(key).status_code, 410)

    def test_enrollment_resets_for_changed_identity_and_unusable_face(self):
        key = self.start("register")
        self.assertEqual(self.submit_frames(key, 4).json()["count"], 4)
        self.engine.feature.return_value = OTHER
        self.assertEqual(self.frame(key).json()["count"], 0)
        self.assertEqual(self.submit_frames(key, 3).json()["count"], 3)
        # FaceEngine maps missing and multiple faces to the same unusable result.
        self.engine.feature.return_value = None
        self.assertEqual(self.frame(key).json()["count"], 0)
        self.engine.feature.return_value = OWNER
        self.assertEqual(self.submit_frames(key, 11).json()["count"], 11)
        self.assertIsNone(self.account_row())
        self.assertTrue(self.frame(key).json()["done"])

    def test_server_timing_rejects_eight_matches_before_two_seconds(self):
        self.register_account()
        key = self.start("login")
        for _ in range(8):
            result = self.frame(key, interval=0.25).json()
        self.assertFalse(result["done"])
        self.assertEqual(result["count"], 8)
        self.assertTrue(self.frame(key, interval=0.25).json()["done"])

    def test_cancel_wins_while_frame_is_processing(self):
        key = self.start("register")
        self.submit_frames(key, 11)
        processing, release = Event(), Event()
        result = []

        def last_embedding(frame):
            processing.set()
            release.wait(5)
            return OWNER

        self.engine.feature.side_effect = last_embedding
        worker = Thread(target=lambda: result.append(self.frame(key)))
        worker.start()
        try:
            self.assertTrue(processing.wait(5))
            self.assertEqual(self.frame(key).status_code, 409)
            self.assertEqual(self.client.delete("/api/verification",
                headers={"X-MediLock-Verification": key}).status_code, 200)
        finally:
            release.set()
            worker.join(5)
        self.assertEqual(result[0].status_code, 410)
        self.assertEqual(self.frame(key).status_code, 410)
        self.assertIsNone(self.account_row())

    def test_deadlines_invalid_jpeg_and_size_fail_closed(self):
        self.assertEqual(self.frame(self.start("register"), interval=31).status_code, 410)
        for payload, media_type, status in (
            (b"bad", "image/jpeg", 400),
            (jpeg((1281, 96)), "image/jpeg", 400),
            (b"x" * (backend.FRAME_LIMIT + 1), "image/jpeg", 413),
            (self.frame_bytes, "image/png", 415),
        ):
            with self.subTest(status=status):
                key = self.start("register")
                self.assertEqual(self.frame(key, content=payload, media_type=media_type).status_code, status)
                self.assertEqual(self.frame(key).status_code, 410)
        self.assertIsNone(self.account_row())

    def test_dongle_removal_on_final_frame_blocks_account_creation(self):
        key = self.start("register")
        self.submit_frames(key, 11)

        def unplug(frame):
            self.dongle.return_value = False
            return OWNER

        self.engine.feature.side_effect = unplug
        self.assertIn("flashdisk", self.frame(key).json()["detail"])
        self.assertEqual(self.frame(key).status_code, 410)
        self.assertIsNone(self.account_row())

    def test_account_changes_before_final_frame_block_login(self):
        self.register_account()
        key = self.start("login")
        self.submit_frames(key, 7)
        with self.store.connection(write=True) as db:
            db.execute("UPDATE users SET active=0,generation=generation+1 WHERE username='medic'")
        self.assertIn("Status akun berubah", self.frame(key).json()["detail"])
        self.assertEqual(self.frame(key).status_code, 410)
        self.assertEqual(self.client.get("/api/me").status_code, 401)

    def test_missing_model_requires_setup_before_allocating_camera_attempt(self):
        with patch.object(backend.face_auth, "FaceEngine", side_effect=backend.face_auth.FaceAuthError):
            response = self.client.post("/api/register", json=CREDENTIALS)
        self.assertEqual(response.status_code, 503)
        self.assertIn("setup_face_models.py", response.json()["detail"])
        self.assertIsNone(self.account_row())

    def test_local_bootstrap_profile_works_in_web_admin_login(self):
        with patch("medilock_store.capture", return_value=[OWNER] * 12) as capture:
            self.store.register("admin", PASSWORD, first_admin=True)
            with self.assertRaisesRegex(ValueError, "Administrator awal sudah ada"):
                self.store.register("second_admin", PASSWORD, first_admin=True)
            capture.assert_called_once()
        key = self.start("login", {"username": "admin", "password": PASSWORD})
        self.assertEqual(self.submit_frames(key, 8).json()["user"]["role"], "admin")
        self.assertEqual(self.client.get("/api/admin/accounts").status_code, 200)

    def test_legacy_database_copy_retains_id_password_and_clinical_record(self):
        original = self.store.path.with_name("legacy.db")
        copied = self.store.path.with_name("copied.db")
        salt = b"\x11" * 16
        password_hash = backend.core.hash_password(PASSWORD, salt)
        db = sqlite3.connect(original)
        with db:
            db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, salt TEXT, hash TEXT, dibuat TEXT)")
            db.execute("CREATE TABLE records (id INTEGER PRIMARY KEY, user_id INTEGER, tanggal TEXT, kategori TEXT, pasien_enc TEXT, catatan_enc TEXT)")
            db.execute("INSERT INTO users VALUES (42,'former',?,?,'2026-01-01')", (salt.hex(), password_hash))
            db.execute("INSERT INTO records VALUES (7,42,'2026-01-01','LAB',?,?)", (
                backend.core.super_encrypt("Pasien demo", PASSWORD),
                backend.core.super_encrypt("Catatan lama", PASSWORD),
            ))
        target = sqlite3.connect(copied)
        db.backup(target)
        target.close()
        db.close()
        legacy = Store(copied)
        with TestClient(backend.create_app(legacy), headers={"X-MediLock": "1"}) as client:
            credentials = {"username": "former", "password": PASSWORD}
            self.assertIn("reenroll_face.py", client.post("/api/login", json=credentials).json()["detail"])
            with patch("medilock_store.capture", return_value=[OWNER] * 12) as capture:
                with self.assertRaisesRegex(ValueError, "password salah"):
                    legacy.reenroll("former", "salah")
                self.dongle.return_value = False
                with self.assertRaisesRegex(ValueError, "flashdisk"):
                    legacy.reenroll("former", PASSWORD)
                capture.assert_not_called()
                self.dongle.return_value = True
                legacy.reenroll("former", PASSWORD)
            challenge = client.post("/api/login", json=credentials).json()
            for _ in range(8):
                self.now += 0.34
                response = client.post("/api/verification/frame", content=self.frame_bytes,
                    headers={"Content-Type": "image/jpeg", "X-MediLock-Verification": challenge["verification_id"]})
            self.assertTrue(response.json()["done"])
            records = client.get("/api/legacy").json()
            self.assertEqual([(row["user_id"], row["note"]) for row in records], [(42, "Catatan lama")])
            self.assertEqual(legacy.check_credentials("former", PASSWORD)["hash"], password_hash)
            self.assertEqual(PatientAccess(legacy, 42, "former", PASSWORD).records()[0]["id"], 7)
