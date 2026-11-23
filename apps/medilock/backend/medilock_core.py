import os
import re
import json
import time
import base64
import hashlib
import hmac
import secrets
import sqlite3
import string
import ctypes
from datetime import datetime
try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ====================== KONFIGURASI ======================
DONGLE_WAJIB = True            # False hanya untuk testing tanpa flashdisk
DONGLE_HANYA_REMOVABLE = True  # Ubah ke False jika flashdisk tidak terdeteksi
DONGLE_KEY = "KUNCI-MEDILOCK-2026"  # isi file license.key di flashdisk
DIFFICULTY = "000"             # tingkat kesulitan proof of work

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../MediLock_Local"))
DATA = os.path.join(BASE, "data")
DB_FILE = os.path.join(DATA, "medilock.db")
KATEGORI = ["Hasil Laboratorium", "Resep Dokter", "Catatan Pemeriksaan"]
TAG_KATEGORI = {"Hasil Laboratorium": "LAB", "Resep Dokter": "RESEP", "Catatan Pemeriksaan": "PERIKSA"}

def cek_dongle():
    if not DONGLE_WAJIB:
        return True
    if not hasattr(ctypes, "windll"):
        return False
    for huruf in string.ascii_uppercase:
        root = f"{huruf}:\\"
        if DONGLE_HANYA_REMOVABLE and ctypes.windll.kernel32.GetDriveTypeW(root) != 2:
            continue
        path = root + "license.key"
        if os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    if f.read().strip() == DONGLE_KEY:
                        return True
            except OSError:
                pass
    return False


# ====================== 2. PASSWORD (HASH) ======================
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000).hex()


# ====================== 3. SUPER ENKRIPSI: VIGENERE + LFSR ======================
def vigenere_enc(data: bytes, key: bytes) -> bytes:
    return bytes((b + key[i % len(key)]) % 256 for i, b in enumerate(data))


def vigenere_dec(data: bytes, key: bytes) -> bytes:
    return bytes((b - key[i % len(key)]) % 256 for i, b in enumerate(data))


def lfsr_keystream(seed: int, n: int) -> bytes:
    """LFSR 16-bit, polinomial x^16 + x^14 + x^13 + x^11 + 1."""
    state = seed & 0xFFFF
    if state == 0:
        state = 0xACE1
    out = bytearray()
    for _ in range(n):
        byte = 0
        for _ in range(8):
            out_bit = state & 1
            fb = (state ^ (state >> 2) ^ (state >> 3) ^ (state >> 5)) & 1
            state = (state >> 1) | (fb << 15)
            byte = (byte << 1) | out_bit
        out.append(byte)
    return bytes(out)


def _lfsr_xor(data: bytes, password: str) -> bytes:
    seed = int.from_bytes(hashlib.sha256(password.encode()).digest()[:2], "big")
    ks = lfsr_keystream(seed, len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


def super_encrypt(teks: str, password: str) -> str:
    """Plaintext -> Vigenere -> LFSR (XOR) -> Base64."""
    v = vigenere_enc(teks.encode("utf-8"), password.encode())
    return base64.b64encode(_lfsr_xor(v, password)).decode()


def super_decrypt(cipher_b64: str, password: str) -> str:
    """Base64 -> LFSR (XOR) -> Vigenere -> Plaintext."""
    v = _lfsr_xor(base64.b64decode(cipher_b64), password)
    return vigenere_dec(v, password.encode()).decode("utf-8")


# ====================== 4. RSA (UNTUK FILE) ======================
def _is_prime(n, k=20):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29):
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(k):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def _gen_prime(bits):
    while True:
        c = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if _is_prime(c):
            return c


def rsa_keygen(bits=1024):
    e = 65537
    while True:
        p, q = _gen_prime(bits // 2), _gen_prime(bits // 2)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if phi % e != 0:
            break
    return {"n": p * q, "e": e, "d": pow(e, -1, phi), "p": p, "q": q}


def rsa_encrypt_bytes(data: bytes, key) -> bytes:
    n, e = key["n"], key["e"]
    k = (n.bit_length() + 7) // 8
    size = k - 2                      # 1 byte untuk prefix 0x01
    out = bytearray(b"RSAF")
    for i in range(0, len(data), size):
        m = int.from_bytes(b"\x01" + data[i:i + size], "big")
        out += pow(m, e, n).to_bytes(k, "big")
    return bytes(out)


def rsa_decrypt_bytes(blob: bytes, key) -> bytes:
    if blob[:4] != b"RSAF":
        raise ValueError("Bukan file hasil enkripsi RSA aplikasi ini.")
    n, d, p, q = key["n"], key["d"], key["p"], key["q"]
    k = (n.bit_length() + 7) // 8
    dp, dq, qinv = d % (p - 1), d % (q - 1), pow(q, -1, p)
    out = bytearray()
    body = blob[4:]
    for i in range(0, len(body), k):
        c = int.from_bytes(body[i:i + k], "big")
        m1, m2 = pow(c, dp, p), pow(c, dq, q)       # CRT supaya lebih cepat
        m = m2 + ((qinv * (m1 - m2)) % p) * q
        raw = m.to_bytes((m.bit_length() + 7) // 8, "big")
        out += raw[1:]                               # buang prefix 0x01
    return bytes(out)


def path_rsa(username):
    return os.path.join(DATA, f"rsa_{username}.json")


def muat_rsa(username):
    """Tiap akun punya pasangan kunci RSA sendiri."""
    path = path_rsa(username)
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    key = rsa_keygen(1024)
    with open(path, "w") as f:
        json.dump(key, f)
    return key


# ====================== 5. STEGANOGRAFI LSB ======================
def stego_embed(src, dst, payload: bytes):
    with Image.open(src) as source:
        img = source.convert("RGB")
    pixels = bytearray(img.tobytes())
    data = len(payload).to_bytes(4, "big") + payload
    if len(data) * 8 > len(pixels):
        raise ValueError("Gambar terlalu kecil untuk pesan ini.")
    for index, value in enumerate(data):
        for bit in range(8):
            offset = index * 8 + bit
            pixels[offset] = (pixels[offset] & 0xFE) | ((value >> (7 - bit)) & 1)
    Image.frombytes("RGB", img.size, bytes(pixels)).save(dst, "PNG")


def stego_extract(src) -> bytes:
    with Image.open(src) as source:
        pixels = source.convert("RGB").tobytes()

    def read_bytes(start, count):
        result = bytearray(count)
        for index in range(count):
            for bit in range(8):
                result[index] = (result[index] << 1) | (pixels[start + index * 8 + bit] & 1)
        return bytes(result)

    if len(pixels) < 32:
        raise ValueError("Tidak ada pesan tersembunyi di gambar ini.")
    length = int.from_bytes(read_bytes(0, 4), "big")
    if length <= 0 or (length + 4) * 8 > len(pixels):
        raise ValueError("Tidak ada pesan tersembunyi di gambar ini.")
    return read_bytes(32, length)


def sha256(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def hitung_hash(idx, ts, data, prev, nonce):
    return sha256(f"{idx}|{ts}|{data}|{prev}|{nonce}")




