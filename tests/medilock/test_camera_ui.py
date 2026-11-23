"""Browser tests with Chromium's fake webcam and a temporary MediLock database."""
from contextlib import ExitStack
import os
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic, sleep
from unittest import TestCase, skipUnless
from unittest.mock import patch

import uvicorn

from .test_face_api import OTHER, OWNER, PASSWORD, Store, backend

try:
    from playwright.sync_api import expect, sync_playwright
except ImportError:
    sync_playwright = None


@skipUnless(sync_playwright and (backend.BUILD / "index.html").is_file(),
            "Requires Playwright Chromium and npm run build in apps/medilock/frontend")
class CameraUITest(TestCase):
    @classmethod
    def setUpClass(cls):
        stack = ExitStack()
        cls.addClassCleanup(stack.close)
        database = Path(stack.enter_context(TemporaryDirectory())) / "ui.db"
        cls.dongle = stack.enter_context(patch.object(backend.core, "cek_dongle", return_value=True))
        cls.engine = stack.enter_context(patch.object(backend.face_auth, "FaceEngine")).return_value
        cls.engine.feature.return_value = OWNER
        server = uvicorn.Server(uvicorn.Config(backend.create_app(Store(database)), log_level="error"))
        listener = stack.enter_context(socket.socket())
        listener.bind(("127.0.0.1", 0))
        cls.url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        thread = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()

        def stop():
            server.should_exit = True
            thread.join(5)

        stack.callback(stop)
        deadline = monotonic() + 5
        while not server.started:
            if not thread.is_alive() or monotonic() >= deadline:
                raise RuntimeError("MediLock test server did not start.")
            sleep(0.02)

        playwright = stack.enter_context(sync_playwright())
        cls.browser = playwright.chromium.launch(
            executable_path=os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE"),
            args=["--use-fake-device-for-media-stream"],
        )
        stack.callback(cls.browser.close)

    def page(self, *, script=None, allow_camera=True):
        context = self.browser.new_context(base_url=self.url, permissions=["camera"] if allow_camera else [])
        self.addCleanup(context.close)
        page = context.new_page()
        page.add_init_script(script or """
            const openCamera = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
            navigator.mediaDevices.getUserMedia = async options => {
              window.testStream = await openCamera(options);
              return window.testStream;
            };
        """)
        page.goto(self.url)
        return page

    def submit(self, page, username, *, enrollment):
        if enrollment:
            page.get_by_role("button", name="Daftar", exact=True).click()
        page.get_by_label("Username", exact=True).fill(username)
        page.locator('input[name="password"]').fill(PASSWORD)
        if enrollment:
            page.locator('input[name="confirmation"]').fill(PASSWORD)
        page.get_by_role("button", name="Buat Akun" if enrollment else "Masuk", exact=True).click()

    def assert_camera_stopped(self, page):
        self.assertTrue(page.evaluate("window.testStream?.getTracks().every(track => track.readyState === 'ended')"))

    def test_enroll_and_login_release_camera_and_render_clinical_dashboard(self):
        page = self.page()
        self.submit(page, "web_success", enrollment=True)
        expect(page.get_by_role("heading", name="Rekam wajah")).to_be_visible()
        expect(page.get_by_text("Posisikan satu wajah", exact=False)).to_be_visible()
        expect(page.get_by_text("Akun berhasil dibuat.", exact=False)).to_be_visible(timeout=15000)
        self.assert_camera_stopped(page)

        self.submit(page, "web_success", enrollment=False)
        expect(page.get_by_role("heading", name="Verifikasi wajah")).to_be_visible()
        expect(page.get_by_role("button", name="Keluar", exact=True)).to_be_visible(timeout=15000)
        self.assert_camera_stopped(page)

    def test_cancel_after_preview_releases_camera_and_invalidates_id(self):
        page = self.page()
        with page.expect_response(lambda response: response.url.endswith("/api/register")) as started:
            self.submit(page, "web_cancel", enrollment=True)
        key = started.value.json()["verification_id"]
        expect(page.get_by_text("Posisikan satu wajah", exact=False)).to_be_visible()
        with page.expect_response(lambda response: response.request.method == "DELETE"
                                   and response.url.endswith("/api/verification")):
            page.get_by_role("button", name="Batal", exact=True).click()
        self.assert_camera_stopped(page)
        self.assertEqual(page.request.post("/api/verification/frame", data=b"", headers={
            "X-MediLock": "1", "X-MediLock-Verification": key, "Content-Type": "image/jpeg",
        }).status, 410)

    def test_denied_permission_and_camera_busy_show_recovery_instructions(self):
        for name, message in (("NotAllowedError", "Izinkan kamera"), ("NotReadableError", "Tutup aplikasi lain")):
            with self.subTest(name=name):
                page = self.page(allow_camera=False, script=f"""
                    navigator.mediaDevices.getUserMedia = async () => {{ throw new DOMException('', '{name}'); }};
                """)
                self.submit(page, "web_error", enrollment=True)
                expect(page.get_by_role("alert")).to_contain_text(message)
                expect(page.get_by_role("heading", name="Buat akun")).to_be_visible()

    def test_timeout_while_waiting_for_permission_returns_to_form(self):
        page = self.page(allow_camera=False, script="""
            navigator.mediaDevices.getUserMedia = () => new Promise(() => {});
        """)

        def shorten_timeout(route):
            response = route.fetch()
            route.fulfill(response=response, json={**response.json(), "expires_in": 0.2})

        page.route("**/api/register", shorten_timeout)
        self.submit(page, "web_timeout", enrollment=True)
        expect(page.get_by_role("alert")).to_contain_text("Waktu verifikasi habis")

    def test_leaving_page_releases_camera(self):
        page = self.page()
        self.submit(page, "web_leave", enrollment=True)
        expect(page.get_by_text("Posisikan satu wajah", exact=False)).to_be_visible()
        page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))")
        self.assert_camera_stopped(page)
        expect(page.get_by_role("heading", name="Buat akun")).to_be_visible()

    def test_dongle_removed_while_camera_is_active_releases_track(self):
        page = self.page()
        self.submit(page, "web_dongle", enrollment=True)
        expect(page.get_by_text("Posisikan satu wajah", exact=False)).to_be_visible()
        try:
            self.dongle.return_value = False
            expect(page.get_by_role("alert")).to_contain_text("flashdisk")
            self.assert_camera_stopped(page)
        finally:
            self.dongle.return_value = True

    def test_different_face_gets_clear_error_without_waiting_for_timeout(self):
        self.engine.feature.return_value = OWNER
        page = self.page()
        self.submit(page, "web_friend", enrollment=True)
        expect(page.get_by_text("Akun berhasil dibuat.", exact=False)).to_be_visible(timeout=15000)
        self.engine.feature.return_value = OTHER
        self.submit(page, "web_friend", enrollment=False)
        expect(page.get_by_role("alert")).to_contain_text("Wajah tidak cocok", timeout=5000)
        self.assert_camera_stopped(page)
        expect(page.get_by_role("heading", name="Masuk")).to_be_visible()
