"""Generate an editable 14-slide presentation; no private diary data is loaded.

Requires python-pptx. PowerPoint COM is used separately for visual validation.
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT = Path(__file__).resolve().parent
P = Presentation()
P.slide_width, P.slide_height = Inches(13.333333), Inches(7.5)
P.core_properties.title = "Secret Diary — Tugas Akhir Kriptografi"
P.core_properties.subject = "Implementasi kriptografi pada aplikasi buku harian digital"
P.core_properties.author = "Rio Prasetio; Naufal Alwi Rizqillah"
P.core_properties.keywords = "Kriptografi, Secret Diary, RSA, SFace, LFSR, LSB, SQLite"

C = dict(
    paper="F6EEDC",
    card="FFFBF2",
    brown="4A2F27",
    ink="3B2A24",
    muted="806C59",
    gold="B77D24",
    pale="EADCC2",
    rose="A64150",
    green="45683F",
    white="FFFFFF",
    dark="30231E",
)
NOTES = []


def color(name):
    return RGBColor.from_string(C.get(name, name))


def rect(s, x, y, w, h, fill="card", line=None, radius=False):
    shape = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(w),
        Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    if line:
        shape.line.color.rgb = color(line)
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    if radius:
        shape.adjustments[0] = 0.08
    return shape


def text(
    s,
    x,
    y,
    w,
    h,
    value,
    size=18,
    fill="ink",
    bold=False,
    font="Segoe UI",
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
):
    shape = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.01)
    tf.margin_top = tf.margin_bottom = Inches(0.015)
    tf.vertical_anchor = valign
    for i, line in enumerate(value.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.space_after = Pt(5)
        p.font.name = font
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = color(fill)
    return shape


def tag(s, x, y, label, fill="gold", w=1.15):
    rect(s, x, y, w, 0.3, fill, radius=True)
    text(s, x + 0.08, y + 0.025, w - 0.16, 0.24, label, 10, "white", True)


def arrow(s, x, y, w=0.4, h=0.22, fill="gold"):
    shape = s.shapes.add_shape(
        MSO_SHAPE.CHEVRON, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    shape.line.fill.background()


def header(title, section, subtitle=None):
    s = P.slides.add_slide(P.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = color("paper")
    rect(s, 0, 0, 0.16, 7.5, "brown")
    text(s, 0.65, 0.34, 11.8, 0.25, section.upper(), 10, "gold", True)
    text(s, 0.65, 0.88, 12.0, 0.72, title, 31, "brown", True)
    if subtitle:
        text(s, 0.68, 1.68, 11.9, 0.6, subtitle, 16, "muted")
    rect(s, 0.65, 7.01, 12.02, 0.012, "pale")
    text(s, 0.67, 7.12, 9, 0.2, "SECRET DIARY  /  TUGAS AKHIR KRIPTOGRAFI", 9, "muted")
    text(
        s,
        11.65,
        7.08,
        1.0,
        0.28,
        f"{len(P.slides):02d} / 14",
        10,
        "muted",
        align=PP_ALIGN.RIGHT,
    )
    return s


def note(s, title, body, sources):
    value = body + "\n\nRujukan: " + sources
    s.notes_slide.notes_text_frame.text = value
    NOTES.append((title, value))


def card(s, x, y, w, h, number, title, body, accent="gold", body_size=17):
    rect(s, x, y, w, h, "card", radius=True)
    rect(s, x, y + 0.08, 0.045, h - 0.16, accent)
    text(s, x + 0.22, y + 0.18, 0.7, 0.3, number, 12, accent, True)
    text(s, x + 0.22, y + 0.65, w - 0.44, 0.65, title, 21, "brown", True)
    text(s, x + 0.22, y + 1.42, w - 0.44, h - 1.55, body, body_size, "muted")


def banner(s, y, label, accent="brown", h=0.67):
    rect(s, 0.68, y, 11.97, h, accent, radius=True)
    text(s, 0.9, y + 0.14, 11.5, h - 0.16, label, 16, "white")


# 01 — Cover
s = header("", "Tugas akhir / Kriptografi")
rect(s, 8.05, 0, 5.28, 6.99, "brown")
text(s, 0.78, 1.46, 7, 1.8, "Secret\nDiary", 62, "brown", True, "Georgia")
text(
    s,
    0.82,
    3.55,
    6.65,
    0.95,
    "Implementasi kriptografi pada\naplikasi buku harian digital",
    23,
    "muted",
)
rect(s, 0.84, 4.85, 0.65, 0.045, "gold")
text(s, 0.84, 5.13, 6.65, 0.4, "Rio Prasetio  ·  123240136", 19, "brown", True)
text(
    s, 0.84, 5.68, 6.75, 0.75, "Naufal Alwi Rizqillah  ·  123240215", 19, "brown", True
)
# An editable diary illustration, not a fabricated screenshot.
rect(s, 8.88, 1.38, 3.42, 4.53, "dark", radius=True)
rect(s, 9.04, 1.25, 3.12, 4.47, "pale", radius=True)
rect(s, 8.87, 1.17, 3.05, 4.48, "gold", radius=True)
rect(s, 9.08, 1.17, 2.83, 4.48, "brown", "gold", radius=True)
text(
    s,
    9.43,
    1.86,
    2.15,
    0.48,
    "SECRET DIARY",
    17,
    "pale",
    True,
    "Georgia",
    PP_ALIGN.CENTER,
)
rect(s, 9.55, 3.04, 1.62, 0.77, "gold", radius=True)
text(s, 9.64, 3.20, 1.43, 0.45, "LOCKED", 18, "white", True, align=PP_ALIGN.CENTER)
text(
    s,
    8.6,
    6.12,
    4.05,
    0.44,
    "Ceritamu, rahasiamu.",
    19,
    "pale",
    font="Georgia",
    align=PP_ALIGN.CENTER,
)
note(
    s,
    "Judul",
    "Perkenalkan anggota kelompok dan aplikasi Secret Diary. Presentasi membahas integrasi konsep autentikasi, enkripsi, steganografi, serta pemeriksaan integritas. Sebutkan sejak awal bahwa ini implementasi untuk pembelajaran, bukan produk keamanan produksi. Target presentasi sekitar 10–15 menit di luar demo panjang.",
    "README.md; source aplikasi.",
)

# 02 — Problem
s = header(
    "Catatan pribadi membutuhkan perlindungan",
    "01 / Latar belakang",
    "Bukan hanya menyimpan data, tetapi juga mengatur akses dan mendeteksi perubahan.",
)
text(
    s,
    0.85,
    2.63,
    5.0,
    2.8,
    "Siapa yang bisa\nmembaca?\nApa yang berubah?",
    36,
    "brown",
    True,
    "Georgia",
)
for y, n, title, body in [
    (
        2.47,
        "01",
        "Akses tanpa izin",
        "Password saja belum cukup untuk demonstrasi berlapis.",
    ),
    (
        3.77,
        "02",
        "Data terbaca langsung",
        "Catatan perlu diubah menjadi ciphertext sebelum disimpan.",
    ),
    (
        5.07,
        "03",
        "Perubahan tidak terdeteksi",
        "Hash dan rantai blok membantu memeriksa aset tercatat.",
    ),
]:
    rect(s, 6.3, y, 6.1, 1.13, "card", radius=True)
    text(s, 6.52, y + 0.15, 0.55, 0.35, n, 16, "gold", True)
    text(s, 7.15, y + 0.12, 5.0, 0.38, title, 20, "brown", True)
    text(s, 7.15, y + 0.57, 4.95, 0.5, body, 15, "muted")
note(
    s,
    "Latar belakang",
    "Pisahkan tiga kebutuhan: autentikasi membatasi siapa yang boleh masuk, enkripsi menjaga kerahasiaan isi, dan pemeriksaan integritas mengungkap perubahan pada data tercatat. Menyembunyikan pesan lewat steganografi adalah kebutuhan berbeda: menyamarkan keberadaan pesan, bukan menggantikan enkripsi. Tidak ada klaim bahwa satu mekanisme menyelesaikan semua ancaman.",
    "README.md; docs/SUPER_ENCRYPTION.md; docs/BLOCKCHAIN_POW.md.",
)

# 03 — Features
s = header(
    "Satu aplikasi, beberapa konsep kriptografi",
    "02 / Tujuan & fitur",
    "Menghubungkan teori dengan alur penggunaan yang dapat didemonstrasikan.",
)
features = [
    ("01", "Akses berlapis", "Password, wajah,\ndan dongle."),
    ("02", "Diary terenkripsi", "Judul dan isi tidak\ndisimpan sebagai plaintext."),
    ("03", "File RSA", "Enkripsi dan dekripsi\ndengan kunci per akun."),
    ("04", "Pesan dalam gambar", "Payload terenkripsi\ndisisipkan melalui LSB."),
    ("05", "Integritas aset", "Rantai hash dan PoW\nmencatat entri serta file."),
    ("06", "Multi-akun", "Data dan material kunci\ndipisahkan per akun."),
]
for i, (n, t, b) in enumerate(features):
    x, y = 0.68 + (i % 3) * 4.06, 2.44 + (i // 3) * 2.15
    rect(s, x, y, 3.87, 1.94, "card", radius=True)
    text(s, x + 0.2, y + 0.16, 0.48, 0.3, n, 12, "gold", True)
    text(s, x + 0.2, y + 0.55, 3.46, 0.43, t, 20, "brown", True)
    text(s, x + 0.2, y + 1.12, 3.46, 0.7, b, 16, "muted")
note(
    s,
    "Tujuan dan fitur",
    "Berikan ringkasan fitur tanpa membacakan seluruh daftar. Jelaskan bahwa setiap akun mempunyai data, profil wajah, dan pasangan kunci RSA sendiri. Pemisahan akun adalah kontrol aplikasi, bukan enkripsi seluruh database. Demonstrasi selanjutnya menunjukkan bagaimana setiap konsep dipakai pada fungsi yang berbeda.",
    "README.md; diary_app.py.",
)

# 04 — Architecture
s = header(
    "Arsitektur desktop yang modular",
    "03 / Arsitektur",
    "Antarmuka memanggil modul khusus; penyimpanan berlangsung di komputer lokal.",
)
rect(s, 0.83, 2.6, 3.1, 3.15, "brown", radius=True)
text(s, 1.08, 2.9, 2.6, 0.4, "PENGGUNA", 12, "pale", True)
text(s, 1.08, 3.55, 2.6, 0.8, "Python\n+ Tkinter", 27, "white", True)
text(s, 1.08, 4.78, 2.6, 0.6, "diary_app.py", 15, "pale", font="Consolas")
arrow(s, 4.07, 4.01, 0.48, 0.3)
for y, title, body in [
    (2.47, "face_auth.py", "Deteksi & pencocokan wajah"),
    (3.77, "rsa_files.py", "Codec file RSA2 / RSAF"),
    (5.07, "diary_storage.py", "Transaksi & verifikasi rantai"),
]:
    rect(s, 4.74, y, 4.05, 1.11, "card", radius=True)
    text(s, 4.96, y + 0.13, 3.6, 0.35, title, 18, "brown", True, "Consolas")
    text(s, 4.96, y + 0.6, 3.6, 0.34, body, 15, "muted")
arrow(s, 9.0, 4.01, 0.48, 0.3)
rect(s, 9.72, 2.6, 2.83, 3.15, "card", radius=True)
text(s, 9.95, 2.9, 2.35, 0.4, "PENYIMPANAN", 12, "gold", True)
text(s, 9.95, 3.57, 2.35, 0.9, "SQLite\n+ file lokal", 24, "brown", True)
text(s, 9.95, 4.91, 2.35, 0.6, "Entri, blok, kunci,\nprofil wajah", 15, "muted")
note(
    s,
    "Arsitektur",
    "Terangkan alur dari GUI ke modul dan penyimpanan. Algoritma Vigenere, LFSR, dan steganografi masih berada di aplikasi utama; diagram ini menyederhanakan dependensi utama, bukan menyatakan semua algoritma telah dipindah. OpenCV dan NumPy menangani wajah, Pillow menangani gambar, dan SQLite menyimpan akun, entri, serta blok.",
    "diary_app.py; diary_storage.py; rsa_files.py; face_auth.py; requirements.txt.",
)

# 05 — Authentication
s = header(
    "Tiga pemeriksaan sebelum membuka diary",
    "04 / Autentikasi",
    "Urutan login normal: dongle valid → password benar → wajah cocok.",
)
card(
    s,
    0.68,
    2.5,
    3.72,
    2.89,
    "01",
    "Dongle",
    "Flashdisk berisi\nlicense.key yang valid.",
)
arrow(s, 4.49, 3.82, 0.35, 0.24)
card(s, 4.9, 2.5, 3.72, 2.89, "02", "Password", "PBKDF2-HMAC-SHA256\n+ salt per akun.")
arrow(s, 8.71, 3.82, 0.35, 0.24)
card(s, 9.12, 2.5, 3.53, 2.89, "03", "Wajah", "Verifikasi embedding\nYuNet + SFace.")
banner(s, 5.76, "Dongle diperiksa tiap ±5 detik selama sesi aktif; terlepas → logout.")
text(
    s,
    0.88,
    6.57,
    11.75,
    0.28,
    "Catatan: run_demo.py adalah jalur testing tanpa flashdisk fisik, bukan mode final wajib dongle.",
    13,
    "rose",
)
note(
    s,
    "Autentikasi",
    "Password tidak disimpan sebagai plaintext. Implementasi memakai PBKDF2-HMAC-SHA256 dengan 100.000 iterasi dan salt 16 byte yang dihasilkan saat registrasi. Pemeriksaan dongle berbasis isi file, bukan identitas hardware unik; file dapat disalin. Konfigurasi normal mewajibkan dongle, sedangkan run_demo.py sengaja menyediakan pengecualian testing. Jangan menyebut dongle ini tahan penyalinan atau mustahil dibypass karena kontrolnya berada di sisi klien.",
    "diary_app.hash_password; diary_app.cek_dongle; App.login; App._monitor_dongle; run_demo.py.",
)

# 06 — Face
s = header(
    "Dari deteksi wajah ke pencocokan identitas",
    "05 / Biometrik YuNet + SFace",
    "LBPH diganti setelah ditemukan false acceptance pada pengujian pengguna.",
)
steps = [
    ("YuNet", "Wajah & landmark"),
    ("Alignment", "Selaraskan wajah"),
    ("SFace", "Embedding 128D"),
    ("Cosine", "Bandingkan profil"),
]
for i, (title, desc) in enumerate(steps):
    x = 0.68 + i * 3.04
    rect(s, x, 2.5, 2.72, 1.31, "card", radius=True)
    text(s, x + 0.15, 2.71, 2.4, 0.42, title, 22, "brown", True, align=PP_ALIGN.CENTER)
    text(s, x + 0.1, 3.29, 2.52, 0.3, desc, 14, "muted", align=PP_ALIGN.CENTER)
    if i < 3:
        arrow(s, x + 2.79, 3.04, 0.23, 0.2)
for x, big, small in [
    (1.05, "1 wajah", "Tidak memilih wajah pertama"),
    (5.15, "12 sampel", "Pendaftaran berjarak waktu"),
    (9.15, "≥ 2 detik", "Kecocokan stabil saat verifikasi"),
]:
    text(s, x, 4.3, 3.16, 0.62, big, 30, "gold", True)
    text(s, x, 5.05, 3.16, 0.65, small, 16, "muted")
banner(
    s,
    6.17,
    "Threshold perlu diuji pada pengguna nyata. Belum ada liveness detection.",
    "rose",
    0.62,
)
note(
    s,
    "Biometrik",
    "YuNet mendeteksi tepat satu wajah yang memenuhi syarat, lalu SFace membentuk embedding setelah alignment. Profil terdiri dari 12 sampel konsisten; verifikasi membutuhkan minimal 8 kecocokan berjarak waktu yang membentang minimal 2 detik. Skor cosine dibandingkan dengan centroid profil. Threshold 0,5 adalah titik awal yang belum dikalibrasi pada populasi pengguna ini, bukan akurasi 50 persen. Penolakan wajah teman perlu diuji langsung; penambahan frame bukan pengganti kualitas model dan kalibrasi. Foto/video tetap menjadi ancaman tanpa liveness.",
    "face_auth.py; docs/FACE_AUTH.md; https://docs.opencv.org/4.x/d0/dd4/tutorial_dnn_face.html",
)

# 07 — Text cipher
s = header(
    "Super encryption pada judul dan isi",
    "06 / Vigenère + LFSR",
    "Proses berjalan pada byte UTF-8 agar teks Unicode dapat dipulihkan.",
)
for i, (title, desc) in enumerate(
    [
        ("Plaintext", "Byte UTF-8"),
        ("Vigenère", "Penjumlahan byte"),
        ("LFSR", "XOR keystream"),
        ("Base64", "Encoding teks"),
    ]
):
    x = 0.68 + i * 3.04
    rect(s, x, 2.51, 2.72, 1.33, "brown" if i in (1, 2) else "card", radius=True)
    text(
        s,
        x + 0.12,
        2.74,
        2.48,
        0.42,
        title,
        22,
        "white" if i in (1, 2) else "brown",
        True,
        align=PP_ALIGN.CENTER,
    )
    text(
        s,
        x + 0.1,
        3.33,
        2.52,
        0.28,
        desc,
        13,
        "pale" if i in (1, 2) else "muted",
        align=PP_ALIGN.CENTER,
    )
    if i < 3:
        arrow(s, x + 2.79, 3.05, 0.23, 0.2)
rect(s, 0.68, 4.27, 7.57, 1.5, "card", radius=True)
text(s, 0.97, 4.51, 7.05, 0.42, "Cᵢ = (Pᵢ + Kᵢ) mod 256", 24, "brown", font="Cambria")
text(s, 0.97, 5.1, 7.05, 0.35, "Sᵢ = Cᵢ XOR keystreamᵢ", 22, "brown", font="Cambria")
text(s, 8.7, 4.38, 3.6, 0.42, "LFSR 16-bit", 23, "gold", True)
text(
    s,
    8.7,
    4.99,
    3.63,
    0.79,
    "Seed diturunkan dari password;\nbelum memakai nonce per pesan.",
    16,
    "muted",
)
banner(
    s, 6.17, "Base64 adalah encoding, bukan enkripsi. Dekripsi membalik urutan proses."
)
note(
    s,
    "Super encryption",
    "Jelaskan Vigenere versi byte modulo 256, bukan hanya alfabet A–Z. LFSR menghasilkan keystream 16-bit yang di-XOR dengan hasil Vigenere. Base64 hanya mengemas byte agar bisa disimpan sebagai teks. Dekripsi melakukan Base64 decode, XOR keystream yang sama, lalu pengurangan Vigenere. Algoritma ini demonstrasi klasik/stream cipher sederhana; LFSR bukan CSPRNG dan penggunaan ulang seed tanpa nonce membatasi keamanan.",
    "diary_app.vigenere_enc; lfsr_keystream; _lfsr_xor; super_encrypt; super_decrypt; docs/SUPER_ENCRYPTION.md.",
)

# 08 — Storage
s = header(
    "Ciphertext disimpan; transaksi dijaga utuh",
    "07 / SQLite & penyimpanan diary",
    "Yang dienkripsi adalah field judul dan isi, bukan seluruh file database.",
)
rect(s, 0.68, 2.5, 5.26, 3.78, "card", radius=True)
text(s, 0.95, 2.75, 4.7, 0.42, "Tabel entries", 24, "brown", True)
for j, (name, value) in enumerate(
    [
        ("user_id", "Pemilik catatan"),
        ("tanggal", "Waktu penyimpanan"),
        ("judul_enc", "Ciphertext judul"),
        ("isi_enc", "Ciphertext isi"),
    ]
):
    y = 3.44 + j * 0.56
    text(s, 0.98, y, 2.03, 0.35, name, 17, "gold", True, "Consolas")
    text(s, 3.11, y, 2.52, 0.38, value, 16, "muted")
text(
    s,
    0.98,
    5.93,
    4.55,
    0.22,
    "Struktur ilustratif, bukan data akun pribadi.",
    11,
    "muted",
)
text(s, 6.42, 2.6, 5.86, 0.44, "Satu transaksi SQLite", 24, "brown", True)
for y, t in [
    (3.29, "1. INSERT catatan terenkripsi"),
    (4.03, "2. Tambahkan blok entry2"),
    (4.77, "3. COMMIT keduanya"),
]:
    rect(s, 6.42, y, 5.97, 0.59, "brown" if y == 4.77 else "card", radius=True)
    text(s, 6.66, y + 0.12, 5.48, 0.34, t, 18, "white" if y == 4.77 else "brown")
text(
    s,
    6.53,
    5.73,
    5.64,
    0.54,
    "Jika gagal → ROLLBACK keduanya;\nisi form tidak dikosongkan.",
    16,
    "rose",
    True,
)
note(
    s,
    "Penyimpanan diary",
    "SQLite masih menyimpan metadata seperti user_id dan tanggal secara terbuka. Kerahasiaan yang diterapkan mencakup judul dan isi. Fungsi save_entry menyimpan entri dan event entry2 dalam satu transaksi BEGIN IMMEDIATE. Event baru mengikat ID, pemilik, waktu, dan hash atas array JSON judul/isi ciphertext. Ketika penyisipan blok gagal, baris entri juga dibatalkan. Ini atomicity di satu database, berbeda dari transaksi lintas file dan database yang tidak sepenuhnya atomik saat listrik padam.",
    "diary_storage.save_entry; diary_storage._transaction; App.simpan_entri; docs/DATABASE_ENCRYPTION.md.",
)

# 09 — RSA
s = header(
    "RSA untuk file, RSA2 untuk validasi format",
    "08 / Enkripsi file asimetris",
    "Public key mengenkripsi; private key yang sesuai mendekripsi. Ekstensi tetap .rsa.",
)
rect(s, 0.68, 2.49, 5.65, 1.38, "card", radius=True)
text(s, 0.96, 2.69, 5.09, 0.38, "Enkripsi: c = mᵉ mod n", 24, "brown", font="Cambria")
text(s, 0.96, 3.24, 5.09, 0.38, "Dekripsi: m = cᵈ mod n", 24, "brown", font="Cambria")
text(s, 6.86, 2.62, 5.25, 0.45, "1024-bit · kunci per akun", 24, "gold", True)
text(
    s,
    6.86,
    3.23,
    5.3,
    0.55,
    "Implementasi sendiri; dekripsi memakai CRT.\nRSAF lama tetap didukung dengan peringatan.",
    16,
    "muted",
)
text(
    s,
    0.84,
    4.2,
    11.6,
    0.27,
    "HEADER RSA2: 76 BYTE  /  diagram tidak menurut skala ukuran",
    11,
    "gold",
    True,
)
segments = [
    (1.55, "RSA2", "4 byte"),
    (3.45, "Key ID", "32 byte"),
    (3.05, "Panjang asli", "8 byte"),
    (3.45, "SHA-256 plaintext", "32 byte"),
]
x = 0.68
for i, (w, title, desc) in enumerate(segments):
    rect(s, x, 4.68, w - 0.06, 0.95, "brown" if i % 2 == 0 else "gold", radius=True)
    text(
        s,
        x + 0.08,
        4.81,
        w - 0.22,
        0.31,
        title,
        16,
        "white",
        True,
        align=PP_ALIGN.CENTER,
    )
    text(s, x + 0.08, 5.23, w - 0.22, 0.25, desc, 12, "white", align=PP_ALIGN.CENTER)
    x += w
text(
    s,
    0.86,
    5.89,
    11.73,
    0.4,
    "Body: blok ciphertext RSA berukuran tetap; panjang, prefix, key ID, dan checksum diperiksa.",
    16,
    "muted",
)
text(
    s,
    0.86,
    6.48,
    11.7,
    0.3,
    "Checksum ≠ autentisitas. Masih textbook RSA deterministik, tanpa OAEP.",
    16,
    "rose",
    True,
)
note(
    s,
    "RSA dan RSA2",
    "Rumus pada slide adalah prinsip RSA; implementasi dekripsi memakai CRT untuk mempercepat. Ukuran modulus yang ditargetkan adalah 1024-bit. RSA2 menambahkan identitas kunci, panjang asli, dan hash plaintext pada header 76 byte. Ia mendeteksi kerusakan tidak sengaja, truncation, struktur salah, dan kunci berbeda. Checksum tidak ditandatangani: pihak yang memegang public key dapat membuat file pengganti. Tidak ada OAEP, sehingga jangan menyebutnya format enkripsi aman untuk produksi. RSAF lama dibaca dengan validasi struktural tetapi tidak mempunyai checksum.",
    "rsa_files.py; docs/RSA.md; docs/FILE_ENCRYPTION.md.",
)

# 10 — LSB
s = header(
    "Menyamarkan keberadaan pesan dalam PNG",
    "09 / Steganografi LSB",
    "Pesan tetap dienkripsi lebih dahulu; steganografi tidak menggantikan enkripsi.",
)
rect(s, 0.68, 2.49, 5.45, 3.65, "brown", radius=True)
text(s, 0.97, 2.78, 4.87, 0.37, "SATU NILAI KANAL WARNA", 12, "pale", True)
text(s, 0.97, 3.55, 4.87, 0.6, "11001010", 37, "white", font="Consolas")
text(s, 0.98, 4.33, 4.86, 0.31, "Sisipkan bit pesan: 1", 18, "pale")
text(s, 0.97, 5.01, 4.87, 0.6, "11001011", 37, "white", font="Consolas")
text(s, 6.69, 2.59, 5.63, 0.4, "Alur penyisipan", 24, "brown", True)
for i, label in enumerate(
    [
        "Enkripsi pesan → payload byte",
        "Tambahkan panjang payload (4 byte)",
        "Ubah LSB kanal RGB",
        "Simpan gambar hasil sebagai PNG",
    ]
):
    y = 3.3 + i * 0.67
    text(s, 6.72, y, 0.43, 0.35, f"{i + 1:02d}", 14, "gold", True)
    text(s, 7.29, y, 5.05, 0.43, label, 17, "ink")
banner(
    s,
    6.27,
    "Kapasitas terbatas oleh jumlah piksel; PNG menjaga bit karena bersifat lossless.",
    h=0.57,
)
note(
    s,
    "Steganografi",
    "Contoh biner di kiri adalah ilustrasi satu kanal, bukan foto atau hasil pengukuran. Mengganti LSB dari nol menjadi satu mengubah nilai kanal sebesar satu. Implementasi mengonversi gambar ke RGB, menyimpan panjang payload pada 32 bit pertama, lalu payload. Ekstraksi membaca panjang, mengambil byte, dan mendekripsi menggunakan password akun. Kapasitas payload byte adalah floor((3WH - 32)/8). Jangan menyimpan hasil sebagai JPEG atau mengubah ukuran gambar karena payload bisa rusak.",
    "diary_app.stego_embed; stego_extract; App.sisip; App.ekstrak; docs/STEGANOGRAFI_LSB.md.",
)

# 11 — Chain
s = header(
    "Rantai hash mencocokkan riwayat dengan aset",
    "10 / Blockchain sederhana",
    "SHA-256 + proof of work lokal; bukan jaringan blockchain terdistribusi.",
)
for i, (title, body) in enumerate(
    [
        ("GENESIS", "prev = 0\nhash = 000…"),
        ("ENTRY2", "prev = hash sebelumnya\nID + pemilik + waktu + hash"),
        ("FILE2", "prev = hash sebelumnya\nPath absolut + pemilik + hash"),
    ]
):
    x = 0.68 + i * 4.07
    rect(s, x, 2.56, 3.66, 1.73, "brown", radius=True)
    text(s, x + 0.2, 2.79, 3.25, 0.38, title, 19, "white", True)
    text(s, x + 0.2, 3.39, 3.25, 0.72, body, 14, "pale")
    if i < 2:
        arrow(s, x + 3.73, 3.28, 0.28, 0.24)
text(
    s,
    0.85,
    4.48,
    11.6,
    0.3,
    "Skema ilustratif. PoW mencari nonce agar hash diawali “000”.",
    13,
    "muted",
)
for i, (title, body) in enumerate(
    [
        ("Rantai", "Hash, prev_hash,\ngenesis & urutan indeks"),
        ("Diary", "Ciphertext, metadata,\ndan entri tanpa blok"),
        ("File", "Keberadaan, lokasi,\ndan hash ciphertext"),
    ]
):
    x = 0.68 + i * 4.07
    text(s, x + 0.15, 5.05, 3.37, 0.37, title, 21, "gold", True)
    text(s, x + 0.15, 5.59, 3.37, 0.73, body, 16, "muted")
text(
    s,
    0.85,
    6.55,
    11.8,
    0.26,
    "File hilang / berubah → gagal atau belum terverifikasi, bukan sukses.",
    15,
    "rose",
    True,
)
note(
    s,
    "Blockchain",
    "Setiap hash mengikat indeks, timestamp blok, data, prev_hash, dan nonce. Difficulty tiga nol adalah demonstrasi ringan, bukan bukti bahwa penulisan ulang mustahil. Event entry2 melindungi metadata dan ciphertext, sementara file2 menyimpan path absolut dan hash file. Verifikator mendeteksi chain kosong, genesis salah, index gap, entri orphan, dan aset tidak cocok. Event legacy masih dibaca tanpa mengubah hash lamanya. Tanpa checkpoint eksternal, beberapa penghapusan ekor atau penulisan ulang riwayat penuh tidak dapat diketahui. Pemindahan file2 dari lokasi tercatat menyebabkan verifikasi gagal/belum lengkap.",
    "diary_storage.block_hash; save_entry; file_event; verify_chain; docs/BLOCKCHAIN_POW.md.",
)

# 12 — Tests
s = header(
    "Pengujian otomatis, bukan klaim akurasi wajah",
    "11 / Hasil pengujian",
    "Suite dijalankan ulang saat presentasi ini disusun: 146 tes lulus.",
)
rect(s, 0.68, 2.47, 3.37, 3.25, "brown", radius=True)
text(s, 0.94, 2.86, 2.85, 1.14, "146", 76, "white", True, align=PP_ALIGN.CENTER)
text(s, 0.94, 4.31, 2.85, 0.4, "TES LULUS", 18, "pale", True, align=PP_ALIGN.CENTER)
text(
    s,
    0.94,
    5.02,
    2.85,
    0.36,
    "unittest · data sementara",
    13,
    "pale",
    align=PP_ALIGN.CENTER,
)
for i, (title, body) in enumerate(
    [
        ("Teks & gambar", "Roundtrip Unicode dan LSB"),
        ("RSA", "Format, kunci, checksum"),
        ("Transaksi", "Rollback diary + blok"),
        ("Rantai hash", "Manipulasi & aset hilang"),
        ("Biometrik", "Keputusan & pembatalan"),
        ("Integrasi", "Alur modul dan GUI mock"),
    ]
):
    x, y = 4.39 + (i % 2) * 4.17, 2.51 + (i // 2) * 1.1
    rect(s, x, y, 3.94, 0.94, "card", radius=True)
    text(s, x + 0.16, y + 0.1, 3.62, 0.34, title, 18, "brown", True)
    text(s, x + 0.16, y + 0.56, 3.62, 0.28, body, 13, "muted")
rect(s, 0.68, 6.01, 11.97, 0.69, "card", radius=True)
text(
    s,
    0.94,
    6.2,
    11.4,
    0.35,
    "python -B -m unittest discover -s tests -v",
    18,
    "brown",
    font="Consolas",
)
note(
    s,
    "Pengujian",
    "Angka 146 diperoleh dari menjalankan ulang suite saat deck dibuat; tidak ada persentase akurasi biometrik yang diukur. Tes memakai database in-memory dan direktori sementara, bukan diary pribadi. Sebagian kamera/GUI dimock untuk menguji logika dan jalur gagal. Uji gabungan menggunakan algoritma keygen aplikasi, enkripsi/dekripsi, penyimpanan entri, dan file di luar folder proyek. Pengujian hardware, usability, dan false acceptance/false rejection pada manusia tetap harus dilakukan langsung.",
    "tests/; hasil python -B -m unittest discover -s tests (146 tests, OK).",
)

# 13 — Demo
s = header(
    "Demo: dari login sampai verifikasi integritas",
    "12 / Demonstrasi aplikasi",
    "Siapkan akun percobaan, file kecil, gambar PNG, dan dongle sebelum presentasi.",
)
rect(s, 0.68, 2.35, 11.97, 0.54, "brown", radius=True)
text(
    s,
    0.94,
    2.46,
    11.4,
    0.32,
    "MODE NORMAL  →  python diary_app.py  →  dongle valid diperlukan",
    17,
    "white",
    font="Consolas",
)
items = [
    ("01", "Login", "Dongle + password + wajah"),
    ("02", "Tulis diary", "Simpan, lalu tunjukkan ciphertext"),
    ("03", "File RSA", "Enkripsi → dekripsi → bandingkan"),
    ("04", "Steganografi", "Sisipkan dan ekstrak pesan"),
    ("05", "Blockchain", "Verifikasi aset percobaan"),
    ("06", "Uji penolakan", "Cabut dongle → logout"),
]
for i, (n, t, b) in enumerate(items):
    x, y = 0.68 + (i % 3) * 4.06, 3.2 + (i // 3) * 1.56
    rect(s, x, y, 3.87, 1.35, "card", radius=True)
    text(s, x + 0.16, y + 0.1, 0.52, 0.3, n, 12, "gold", True)
    text(s, x + 0.16, y + 0.47, 3.53, 0.4, t, 20, "brown", True)
    text(s, x + 0.16, y + 0.98, 3.53, 0.29, b, 13, "muted")
text(
    s,
    0.86,
    6.56,
    11.75,
    0.28,
    "Jika menguji manipulasi data, gunakan salinan / aset dummy. Jangan ubah database pribadi saat demo.",
    13,
    "rose",
)
note(
    s,
    "Demo",
    "Gunakan python diary_app.py untuk membuktikan dongle wajib pada mode normal; run_demo.py tidak boleh dipakai sebagai bukti kewajiban flashdisk. Siapkan data dummy agar tidak menampilkan isi diary atau private key pribadi. Untuk hasil dekripsi gunakan nama baru karena aplikasi menolak overwrite. Jika ingin menunjukkan file diubah, siapkan aset disposable lalu tunjukkan bahwa verifikasi berubah menjadi gagal; jangan merusak database yang dipakai sehari-hari. Pencabutan dongle memicu logout pada interval monitor berikutnya, bukan selalu instan.",
    "README.md; App.login; App.enkripsi_file; App.dekripsi_file; App._monitor_dongle; App.cek_chain.",
)

# 14 — Conclusion
s = header(
    "Terintegrasi, teruji, tetap punya batas",
    "13 / Kesimpulan",
    "Implementasi pembelajaran yang menghubungkan teori kriptografi dengan aplikasi nyata.",
)
rect(s, 0.68, 2.45, 5.82, 3.36, "brown", radius=True)
text(s, 0.96, 2.76, 5.27, 0.42, "HASIL UTAMA", 13, "pale", True)
text(
    s,
    0.96,
    3.43,
    5.19,
    1.0,
    "Autentikasi · kerahasiaan\n· pemeriksaan integritas",
    25,
    "white",
    True,
)
text(
    s,
    0.96,
    4.88,
    5.18,
    0.63,
    "Alur utama terintegrasi dan\n146 tes otomatis lulus.",
    18,
    "pale",
)
text(s, 7.0, 2.69, 5.24, 0.4, "BATAS KEAMANAN", 13, "rose", True)
for i, label in enumerate(
    [
        "RSA tanpa OAEP; LFSR masih sederhana.",
        "Private key & profil belum dienkripsi at-rest.",
        "Belum ada liveness; threshold perlu evaluasi.",
        "Rantai lokal, tanpa checkpoint tepercaya.",
    ]
):
    text(s, 7.0, 3.38 + i * 0.56, 5.28, 0.49, label, 16, "muted")
rect(s, 0.68, 6.12, 11.97, 0.64, "gold", radius=True)
text(
    s,
    0.94,
    6.22,
    11.45,
    0.42,
    "Terima kasih — pertanyaan & diskusi",
    23,
    "white",
    True,
    align=PP_ALIGN.CENTER,
)
note(
    s,
    "Kesimpulan",
    "Tutup dengan tiga kontribusi utama: autentikasi berlapis, perlindungan isi melalui enkripsi, dan deteksi perubahan aset tercatat. Keandalan transaksi dan penolakan file rusak telah diperbaiki dan diuji. Hindari kesimpulan '100 persen aman': OAEP, algoritma simetris modern yang terautentikasi, perlindungan kunci at-rest, liveness, serta evaluasi pengguna nyata adalah arah pengembangan. Jika diminta menjelaskan kesesuaian rubrik, cocokkan dengan instruksi dosen; deck ini berdasarkan implementasi, bukan rubrik yang belum diberikan.",
    "README.md bagian Catatan Keamanan; docs/RSA.md; docs/FACE_AUTH.md; docs/BLOCKCHAIN_POW.md.",
)


def refine_layout():
    # Heights checked against PowerPoint's actual Segoe UI / Georgia rendering.
    heights = {
        (1, 8): 2.2,
        (4, 10): 1.06,
        (7, 25): 0.45,
        (8, 26): 0.70,
        (9, 9): 0.49,
        (9, 10): 0.49,
        (9, 12): 0.72,
        (10, 10): 0.72,
        (10, 12): 0.72,
        (10, 13): 0.49,
        (12, 9): 1.40,
        (14, 11): 0.78,
    }
    for (slide_no, shape_no), height in heights.items():
        P.slides[slide_no - 1].shapes[shape_no - 1].height = Inches(height)
    P.slides[0].shapes[7].top = Inches(1.2)
    P.slides[1].shapes[7].width = Inches(5.1)
    for shape_no in (12, 16, 20):
        for paragraph in P.slides[1].shapes[shape_no - 1].text_frame.paragraphs:
            paragraph.font.size = Pt(14)


def main():
    assert len(P.slides) == 14
    refine_layout()
    target = OUT / "Secret-Diary.pptx"
    index = 2
    while target.exists():
        target = OUT / f"Secret-Diary-{index}.pptx"
        index += 1
    P.save(target)
    guide = target.with_suffix(".md")
    guide.write_text(
        "# Catatan Pembicara — Secret Diary\n\n"
        "Rio Prasetio — 123240136\n\nNaufal Alwi Rizqillah — 123240215\n\n"
        "Target: 10–15 menit, di luar demo panjang.\n"
        "Saran pembagian: Rio slide 1–7; Naufal slide 8–14.\n\n"
        + "\n\n".join(
            f"## {i:02d}. {title}\n\n{body}" for i, (title, body) in enumerate(NOTES, 1)
        ),
        encoding="utf-8",
    )
    print(target)
    print(f"14 slides; {target.stat().st_size:,} bytes; speaker notes: {guide.name}")


if __name__ == "__main__":
    main()
