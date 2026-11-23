"""Shared face authentication and browser-frame decoding for MediLock."""
from io import BytesIO
from pathlib import Path
from threading import Lock
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from legacy.diary import face_auth

MODELS = ROOT / "models"
MODEL_ERROR = "Model wajah tidak tersedia atau gagal dimuat. Jalankan python setup_face_models.py di server."
FRAME_LIMIT = 512 * 1024
CAPTURE_LOCK = Lock()


def decode_jpeg(blob):
    try:
        if not blob.endswith(b"\xff\xd9"):
            raise ValueError("JPEG tidak lengkap.")
        with Image.open(BytesIO(blob), formats=["JPEG"]) as image:
            if not (80 <= image.width <= 1280 and 80 <= image.height <= 1280):
                raise ValueError("Ukuran frame tidak valid.")
            return np.array(image.convert("RGB"))[:, :, ::-1].copy()
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        raise ValueError("Kirim satu frame JPEG yang valid dengan sisi 80–1280 piksel.") from error


def capture(access_allowed, templates=None):
    if not CAPTURE_LOCK.acquire(blocking=False):
        raise ValueError("Kamera sedang dipakai. Tutup aplikasi lain yang memakai kamera.")
    try:
        try:
            return face_auth.capture_local(MODELS, access_allowed, templates)
        except face_auth.FaceAuthError as error:
            if any(not (MODELS / name).is_file() for name in
                   (face_auth.DETECTOR_MODEL, face_auth.RECOGNIZER_MODEL)):
                raise ValueError(MODEL_ERROR) from error
            raise ValueError("Kamera atau model wajah gagal. Periksa kamera dan instalasi model di server.") from error
    finally:
        CAPTURE_LOCK.release()
