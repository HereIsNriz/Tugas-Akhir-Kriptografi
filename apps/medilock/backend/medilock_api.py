"""Local, single-worker API and React entry point for MediLock."""
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass
from datetime import date as calendar_date
from pathlib import Path
from threading import Lock
from time import monotonic as face_time
import asyncio
import hmac
import os
import secrets
import time

from fastapi import Query, Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from cryptography.exceptions import InvalidTag
from PIL import UnidentifiedImageError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware

import medilock_core as core
from medilock_faces import FRAME_LIMIT, MODELS, MODEL_ERROR, decode_jpeg, face_auth
from medilock_store import AESGCM, LIMIT, PatientAccess, Store, data_secret, event, wrapping_key

BUILD = Path(__file__).resolve().parents[1] / "frontend" / "dist"
COOKIE = "medilock_session"
TTL = 3600
CAMERA_START_TIMEOUT = 30
MAX_PENDING = 16
VERIFICATION_HEADER = "x-medilock-verification"
IDENTITY_MISMATCH_FRAMES = 3


@dataclass
class PendingFace:
    username: str
    gate: face_auth.EnrollmentGate | face_auth.VerificationGate
    expires: float = 0
    started: bool = False
    busy: bool = False
    credentials: tuple[str, str] | None = None
    owner: int | None = None
    generation: int | None = None
    secret: str | None = None
    templates: list | None = None
    identity_mismatches: int = 0

    @property
    def enrolling(self):
        return self.credentials is not None

    @property
    def timeout(self):
        return face_auth.ENROLLMENT_TIMEOUT if self.enrolling else face_auth.VERIFICATION_TIMEOUT


def create_app(store=None, demo=False):
    sessions = {}
    attempts = {}
    pending = {}
    lock = Lock()
    engine_lock = Lock()
    engine = None

    def prune_pending(now):
        for key, verification in list(pending.items()):
            if verification.expires <= now:
                del pending[key]

    async def expire_pending():
        while True:
            await asyncio.sleep(2)
            await run_in_threadpool(cleanup_pending)

    def cleanup_pending():
        with lock:
            prune_pending(face_time())

    @asynccontextmanager
    async def lifespan(app):
        app.state.store = store if store is not None else Store()
        app.state.store.migrate()
        cleanup = asyncio.create_task(expire_pending())
        try:
            yield
        finally:
            cleanup.cancel()
            with suppress(asyncio.CancelledError):
                await cleanup
            with lock:
                sessions.clear()
                pending.clear()

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])

    @app.middleware("http")
    async def local_requests(request, call_next):
        if request.url.path.startswith("/api/"):
            if request.method != "GET" and request.headers.get("x-medilock") != "1":
                return JSONResponse({"detail": "Permintaan tidak valid."}, status_code=403)
            response = await call_next(request)
            response.headers["Cache-Control"] = "no-store"
            response.headers["X-Content-Type-Options"] = "nosniff"
            return response
        return await call_next(request)

    @app.exception_handler(ValueError)
    async def invalid_input(request, error):
        return JSONResponse({"detail": str(error) or "Data tidak valid."}, status_code=400)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, error):
        return JSONResponse({"detail": "Periksa isian dan format data."}, status_code=422)

    @app.exception_handler(InvalidTag)
    @app.exception_handler(UnidentifiedImageError)
    async def invalid_payload(request, error):
        return JSONResponse({"detail": "Berkas rusak atau kunci tidak cocok."}, status_code=400)

    def account(request: Request):
        token = request.cookies.get(COOKIE)
        with lock:
            session = sessions.get(token)
            if session and (session["expires"] <= time.monotonic() or not core.cek_dongle()):
                sessions.pop(token, None)
                session = None
        if session:
            with request.app.state.store.connection() as db:
                row = db.execute("SELECT * FROM users WHERE id=?", (session["owner"],)).fetchone()
            if row and row["active"] and row["generation"] == session["generation"]:
                return row
            with lock:
                sessions.pop(token, None)
        raise HTTPException(401, "Sesi berakhir. Silakan masuk kembali.")

    def access(request: Request, user=Depends(account)):
        if user["role"] != "medic":
            raise HTTPException(403, "Akses klinis hanya untuk Tenaga Medis.")
        with lock:
            session = sessions.get(request.cookies.get(COOKIE))
        if not session:
            raise HTTPException(401, "Sesi berakhir.")
        return PatientAccess(request.app.state.store, user["id"], user["username"], session["secret"])

    def administrator(user=Depends(account)):
        if user["role"] != "admin":
            raise HTTPException(403, "Akses Administrator diperlukan.")
        return user

    def log(user, action, target=None):
        with user.connection(write=True) as db:
            event(db, user.owner, action, target)

    class Credentials(BaseModel):
        username: str
        password: str

    class Patient(BaseModel):
        name: str
        birth: str = ""
        sex: str = ""

    class Record(BaseModel):
        category: str
        note: str
        date: calendar_date | None = None

    class Revision(BaseModel):
        note: str

    class Link(BaseModel):
        patient: int | None = None
        name: str = ""

    @app.get("/api/status")
    def status():
        return {"demo": demo, "dongle": core.cek_dongle()}

    @app.post("/api/register")
    def register(data: Credentials, request: Request):
        username = data.username.strip().lower()
        credentials = request.app.state.store.prepare_registration(username, data.password)
        return start_camera(PendingFace(username, face_auth.EnrollmentGate(), credentials=credentials))

    @app.post("/api/login")
    def login(data: Credentials, request: Request):
        username = data.username.strip().lower()
        store = request.app.state.store
        now = time.monotonic()
        with lock:
            for key in list(attempts):
                attempts[key] = [t for t in attempts[key] if now - t < 60]
                if not attempts[key]:
                    del attempts[key]
            attempt_key = username if len(username) <= 20 else ""
            recent = attempts.setdefault(attempt_key, [])
            if len(recent) >= 5:
                raise HTTPException(429, "Terlalu banyak percobaan. Coba lagi dalam satu menit.")
            recent.append(now)
        try:
            row = store.check_credentials(username, data.password)
        except ValueError:
            with store.connection(write=True) as db:
                event(db, None, "Login ditolak")
            raise
        return start_camera(PendingFace(
            username, face_auth.VerificationGate(), owner=row["id"], generation=row["generation"],
            secret=data_secret(row, data.password), templates=store.templates(row),
        ))

    def start_camera(verification):
        nonlocal engine
        with engine_lock:
            if engine is None:
                try:
                    engine = face_auth.FaceEngine(MODELS)
                except face_auth.FaceAuthError as error:
                    raise HTTPException(503, MODEL_ERROR) from error
        with lock:
            now = face_time()
            prune_pending(now)
            if len(pending) >= MAX_PENDING:
                raise HTTPException(429, "Terlalu banyak verifikasi aktif. Coba lagi sebentar.")
            key = secrets.token_urlsafe(32)
            verification.expires = now + CAMERA_START_TIMEOUT
            pending[key] = verification
        target = face_auth.ENROLLMENT_SAMPLES if verification.enrolling else face_auth.VERIFICATION_MATCHES
        return {"verification_id": key, "target": target, "expires_in": CAMERA_START_TIMEOUT,
                "capture_timeout": verification.timeout}

    def active_verification(key):
        verification = pending.get(key)
        if verification is None or verification.expires <= face_time():
            pending.pop(key, None)
            raise HTTPException(410, "Verifikasi telah berakhir. Mulai kembali dari formulir.")
        return verification

    def issue_session(verification, row, request, response):
        token = secrets.token_urlsafe(32)
        now = time.monotonic()
        with lock:
            attempts.pop(verification.username, None)
            for expired in [key for key, session in sessions.items() if session["expires"] <= now]:
                del sessions[expired]
            sessions.pop(request.cookies.get(COOKIE), None)
            sessions[token] = {"id": secrets.token_hex(12), "expires": now + TTL, "owner": row["id"],
                               "generation": row["generation"], "secret": verification.secret}
        response.set_cookie(COOKIE, token, max_age=TTL, httponly=True, samesite="strict",
                            secure=request.url.scheme == "https")
        return {"username": row["username"], "role": row["role"]}

    def process_frame(key, verification, blob, received, request, response):
        store = request.app.state.store
        store.require_dongle()
        with lock:
            active_verification(key)
            if not verification.started:
                verification.expires = received + verification.timeout
                verification.started = True
        frame = decode_jpeg(blob)
        with engine_lock:
            with lock:
                active_verification(key)
            try:
                embedding = engine.feature(frame)
            except face_auth.FaceAuthError as error:
                raise HTTPException(503, MODEL_ERROR) from error
        store.require_dongle()
        with lock:
            active_verification(key)
            gate = verification.gate
            if verification.enrolling:
                ready = gate.update(embedding, received)
                count = len(gate.samples)
            else:
                score = face_auth.match_score(embedding, verification.templates) if embedding is not None else None
                if score is None:
                    verification.identity_mismatches = 0
                elif score < face_auth.COSINE_THRESHOLD:
                    verification.identity_mismatches += 1
                else:
                    verification.identity_mismatches = 0
                if verification.identity_mismatches >= IDENTITY_MISMATCH_FRAMES:
                    pending.pop(key, None)
                    raise HTTPException(
                        422,
                        "Wajah tidak cocok dengan akun ini. Pastikan username benar dan gunakan wajah pemilik akun.",
                    )
                ready = gate.update(score, received)
                count = gate.matches
            if not ready:
                return {"done": False, "count": count, "expires_in": verification.expires - face_time()}

        profile = face_auth.encode_profile(gate.samples) if verification.enrolling else None
        with store.connection(write=True) as db:
            with lock:
                active_verification(key)
            if verification.enrolling:
                store.insert_account(db, verification.username, verification.credentials, profile)
            else:
                row = store.confirm_account(db, verification.owner, verification.generation)
                event(db, row["id"], "Login berhasil")
            store.require_dongle()
            with lock:
                active_verification(key)
                del pending[key]
        if verification.enrolling:
            return {"done": True}
        return {"done": True, "user": issue_session(verification, row, request, response)}

    async def read_frame(request):
        if request.headers.get("content-type", "").lower() != "image/jpeg":
            raise HTTPException(415, "Gunakan format image/jpeg.")
        data = bytearray()
        async for chunk in request.stream():
            if len(data) + len(chunk) > FRAME_LIMIT:
                raise HTTPException(413, "Frame kamera melebihi 512 KB.")
            data.extend(chunk)
        return data, face_time()

    @app.post("/api/verification/frame")
    async def verify_frame(request: Request, response: Response):
        key = request.headers.get(VERIFICATION_HEADER)
        with lock:
            verification = active_verification(key)
            if verification.busy:
                raise HTTPException(409, "Frame sebelumnya masih diproses.")
            verification.busy = True
            remaining = verification.expires - face_time()
        try:
            try:
                blob, received = await asyncio.wait_for(read_frame(request), remaining)
            except asyncio.TimeoutError as error:
                raise HTTPException(410, "Waktu verifikasi habis. Mulai kembali dari formulir.") from error
            return await run_in_threadpool(process_frame, key, verification, blob, received, request, response)
        except BaseException:
            with lock:
                pending.pop(key, None)
            raise
        finally:
            with lock:
                verification.busy = False

    @app.delete("/api/verification")
    def cancel_verification(request: Request):
        with lock:
            pending.pop(request.headers.get(VERIFICATION_HEADER), None)
        return {"ok": True}

    @app.post("/api/logout")
    def logout(request: Request, response: Response):
        with lock:
            session = sessions.pop(request.cookies.get(COOKIE), None)
        if session:
            with request.app.state.store.connection(write=True) as db:
                event(db, session["owner"], "Keluar")
        response.delete_cookie(COOKIE)
        return {"ok": True}

    @app.get("/api/me")
    def me(user=Depends(account)):
        return {"username": user["username"], "role": user["role"]}

    @app.get("/api/overview")
    def overview(start: str = Query("", alias="from"), end: str = Query("", alias="to"),
                 user=Depends(access)):
        if start:
            start = calendar_date.fromisoformat(start).isoformat()
        if end:
            end = calendar_date.fromisoformat(end).isoformat()
        if start and end and start > end:
            raise ValueError("Rentang tanggal tidak valid.")
        return user.overview(start, end)

    @app.get("/api/patients")
    def patients(user=Depends(access)):
        return user.patient_details()

    @app.post("/api/patients")
    def add_patient(data: Patient, user=Depends(access)):
        return {"id": user.save_patient(data.name, data.birth, data.sex)}

    def records_for(user, patient=None):
        rows = user.records(patient)
        with user.connection() as db:
            revisions = db.execute("""SELECT rv.* FROM revisions rv JOIN records r ON r.id=rv.record_id
                                       WHERE rv.user_id=? AND r.patient_id IS ? ORDER BY rv.id DESC""",
                                   (user.owner, patient)).fetchall()
        by_record = {}
        for revision in revisions:
            by_record.setdefault(revision["record_id"], []).append({
                "date": revision["ts"], "note": user.decrypt(revision["note_enc"]),
            })
        return [dict(row) | {"note": user.decrypt(row["catatan_enc"]),
                            "name": user.decrypt(row["pasien_enc"]),
                            "revisions": by_record.get(row["id"], [])} for row in rows]

    @app.get("/api/patients/{patient}")
    def profile(patient: int, user=Depends(access)):
        try:
            details = user.patient_details(patient)[0]
        except ValueError as error:
            raise HTTPException(404, "Pasien tidak ditemukan.") from error
        result = {**details, "records": records_for(user, patient),
                **{kind: [dict(row) for row in user.attachments(patient, kind)]
                   for kind in ("document", "image")}}
        log(user, "Profil dibuka", patient)
        return result

    @app.put("/api/patients/{patient}")
    def edit_patient(patient: int, data: Patient, user=Depends(access)):
        return {"id": user.save_patient(data.name, data.birth, data.sex, patient)}

    @app.post("/api/patients/{patient}/records/{record}/revisions")
    def revise(patient: int, record: int, data: Revision, user=Depends(access)):
        user.add_revision(patient, record, data.note)
        return {"ok": True}

    @app.post("/api/patients/{patient}/records")
    def add_record(patient: int, data: Record, user=Depends(access)):
        user.add_record(patient, data.category, data.note, data.date.isoformat() if data.date else None)
        return {"ok": True}

    def read_upload(upload, limit):
        data = upload.file.read(limit + 1)
        if not data or len(data) > limit:
            raise HTTPException(413, "Berkas kosong atau melebihi batas ukuran.")
        return data

    @app.post("/api/patients/{patient}/files/{kind}")
    def add_file(patient: int, kind: str, file: UploadFile = File(),
                 note: str = Form(""), user=Depends(access)):
        user.save_attachment(patient, kind, file.filename or "berkas",
                             file.content_type or "application/octet-stream",
                             read_upload(file, LIMIT), note)
        return {"ok": True}

    @app.get("/api/files/{aid}")
    def attachment(aid: int, encrypted: bool = False, user=Depends(access)):
        blob = user.attachment(aid, encrypted=encrypted)
        log(user, "Ekspor ciphertext" if encrypted else "Lampiran didekripsi", aid)
        return Response(blob, media_type="application/octet-stream")

    @app.get("/api/files/{aid}/note")
    def hidden_note(aid: int, user=Depends(access)):
        note = user.hidden_note(user.attachment(aid))
        log(user, "Pesan citra dibaca", aid)
        return {"note": note}

    @app.get("/api/legacy")
    def legacy(user=Depends(access)):
        result = records_for(user)
        if result:
            log(user, "Catatan lama dibuka")
        return result

    @app.get("/api/legacy/links")
    def legacy_links(user=Depends(access)):
        with user.connection() as db:
            linked = db.execute("""SELECT e.id,e.ts,r.id AS record,p.id AS patient,p.name_enc
                FROM events e JOIN records r ON r.id=e.target AND r.user_id=e.user_id
                JOIN patients p ON p.id=r.patient_id AND p.user_id=r.user_id
                WHERE e.user_id=? AND e.action='Catatan lama ditautkan' ORDER BY e.id DESC""",
                (user.owner,)).fetchall()
        return [{"id": row["id"], "ts": row["ts"], "record": row["record"], "patient": row["patient"],
                 "name": user.decrypt(row["name_enc"])} for row in linked]

    @app.post("/api/legacy/{rid}")
    def link(rid: int, data: Link, user=Depends(access)):
        user.link(rid, data.patient, data.name)
        return {"ok": True}

    @app.get("/api/audit")
    def audit(user=Depends(access)):
        return [dict(row) for row in user.audit()]

    @app.get("/api/audit/chain")
    def chain(user=Depends(access)):
        return user.chain_result()

    @app.post("/api/audit/document")
    def document(file: UploadFile = File(), decrypt: bool = Form(False), user=Depends(access)):
        blob = read_upload(file, LIMIT * 2)
        if decrypt:
            result = user.open_document(blob)
            log(user, "Dokumen terverifikasi didekripsi")
            return Response(result, media_type="application/octet-stream")
        return {"valid": user.verify_document(blob)}

    @app.post("/api/audit/png")
    def png(file: UploadFile = File(), user=Depends(access)):
        return {"note": user.hidden_note(read_upload(file, LIMIT))}

    @app.get("/api/activity")
    def activity(user=Depends(access)):
        with user.connection() as db:
            return [dict(row) for row in db.execute(
                "SELECT id,ts,action FROM events WHERE user_id=? ORDER BY id DESC LIMIT 50", (user.owner,))]

    @app.get("/api/settings")
    def settings(request: Request, user=Depends(account)):
        token = request.cookies.get(COOKIE)
        with lock:
            active = [{"id": value["id"], "current": key == token,
                       "remaining": int(value["expires"] - time.monotonic())}
                      for key, value in sessions.items() if value["owner"] == user["id"]
                      and value["expires"] > time.monotonic() and value["generation"] == user["generation"]]
        return {"username": user["username"], "role": user["role"],
                "notifications": bool(user["notifications"]), "sessions": active}

    class Preferences(BaseModel):
        notifications: bool

    @app.put("/api/settings")
    def preferences(data: Preferences, request: Request, user=Depends(account)):
        with request.app.state.store.connection(write=True) as db:
            db.execute("UPDATE users SET notifications=? WHERE id=?", (data.notifications, user["id"]))
            event(db, user["id"], "Preferensi diperbarui")
        return {"ok": True}

    @app.delete("/api/settings/sessions/{sid}")
    def revoke(sid: str, request: Request, user=Depends(account)):
        with lock:
            for key, value in list(sessions.items()):
                if value["id"] == sid and value["owner"] == user["id"]:
                    del sessions[key]
                    break
            else:
                raise HTTPException(404, "Sesi tidak ditemukan.")
        with request.app.state.store.connection(write=True) as db:
            event(db, user["id"], "Sesi dicabut")
        return {"ok": True}

    class PasswordChange(BaseModel):
        current: str
        replacement: str

    @app.post("/api/settings/password")
    def password(data: PasswordChange, request: Request, user=Depends(account)):
        if len(data.replacement) < 6:
            raise ValueError("Password baru minimal 6 karakter.")
        with request.app.state.store.connection(write=True) as db:
            current = db.execute("SELECT * FROM users WHERE id=?", (user["id"],)).fetchone()
            if not current["active"] or current["generation"] != user["generation"] or not hmac.compare_digest(
                core.hash_password(data.current, bytes.fromhex(current["salt"])), current["hash"]
            ):
                raise ValueError("Password saat ini tidak valid.")
            secret = data_secret(current, data.current)
            salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
            key = wrapping_key(data.replacement, salt)
            wrapped = b"1" + nonce + AESGCM(key).encrypt(nonce, secret.encode(), user["username"].encode())
            db.execute("""UPDATE users SET salt=?, hash=?, wrapped_secret=?, generation=generation+1
                          WHERE id=?""",
                       (salt.hex(), core.hash_password(data.replacement, salt), wrapped, user["id"]))
            event(db, user["id"], "Password diubah")
        return {"ok": True}

    @app.get("/api/admin/accounts")
    def accounts(request: Request, user=Depends(administrator)):
        with request.app.state.store.connection() as db:
            return [dict(row) for row in db.execute("SELECT id,username,role,active FROM users ORDER BY username")]

    class AccountChange(BaseModel):
        active: bool | None = None

    @app.put("/api/admin/accounts/{uid}")
    def set_account(uid: int, data: AccountChange, request: Request, user=Depends(administrator)):
        with request.app.state.store.connection(write=True) as db:
            target = db.execute("SELECT active,role FROM users WHERE id=?", (uid,)).fetchone()
            if not target:
                raise HTTPException(404, "Akun tidak ditemukan.")
            active = bool(target["active"]) if data.active is None else data.active
            if not active and target["role"] == "admin" and target["active"]:
                if db.execute("SELECT COUNT(*) FROM users WHERE active=1 AND role='admin'").fetchone()[0] <= 1:
                    raise ValueError("Administrator aktif terakhir tidak bisa dinonaktifkan.")
            db.execute("UPDATE users SET active=?,generation=generation+1 WHERE id=?", (active, uid))
            event(db, user["id"], "Status atau sesi akun diperbarui", uid)
        return {"ok": True}

    @app.get("/api/admin/events")
    def security_events(request: Request, user=Depends(administrator)):
        with request.app.state.store.connection() as db:
            return [dict(row) for row in db.execute(
                "SELECT id,ts,action,user_id FROM events ORDER BY id DESC LIMIT 100")]

    if BUILD.is_dir():
        app.mount("/", StaticFiles(directory=BUILD, html=True), name="react")

    return app


demo_mode = os.getenv("MEDILOCK_DEMO") == "1"
if demo_mode:
    core.DONGLE_WAJIB = False
app = create_app(demo=demo_mode)

