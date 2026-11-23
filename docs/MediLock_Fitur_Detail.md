# MediLock --- Spesifikasi Fitur Aplikasi

> **Produk:** MediLock --- Secure Medical Record Management System\
> **Frontend:** React\
> **Backend:** FastAPI\
> **Dokumen:** Spesifikasi fitur dan perilaku aplikasi\
> **Status:** Rancangan pengembangan berdasarkan fitur yang sudah
> dijelaskan. Bagian yang berstatus *Usulan* belum boleh dianggap sudah
> tersedia.

------------------------------------------------------------------------

## 1. Tujuan Produk

MediLock adalah aplikasi pengelolaan rekam medis yang mengutamakan
perlindungan data menggunakan autentikasi, enkripsi, steganografi, dan
audit integritas berbasis hash chain.

Aplikasi harus membantu tenaga medis untuk:

1.  Mengelola data pasien.
2.  Mencatat dan membaca riwayat pemeriksaan.
3.  Mengunggah serta mengunduh dokumen medis.
4.  Mengelola citra medis dan pesan rahasia yang disisipkan ke dalam
    gambar.
5.  Melindungi data menggunakan mekanisme kriptografi.
6.  Memeriksa integritas data dan aktivitas melalui audit.

**Prinsip utama:** fitur medis tetap menjadi alur kerja utama; fitur
kriptografi hadir untuk melindungi data dan dapat diperlihatkan secara
transparan melalui halaman keamanan serta laboratorium kriptografi.

## 2. Status Implementasi

Status berikut merujuk pada informasi implementasi MediLock yang telah
dijelaskan. Perlu audit source code dan pengujian sebelum status teknis
dinyatakan final.

  -----------------------------------------------------------------------
  Modul                   Kondisi yang diketahui  Target pengembangan
  ----------------------- ----------------------- -----------------------
  Akun tenaga medis       Registrasi, perekaman   Perkuat validasi,
                          wajah, login            otorisasi, dan
                          username/password dan   pengelolaan sesi
                          verifikasi wajah        

  Dongle USB              Mode dongle dan mode    Jadikan dongle wajib
                          demo tanpa dongle       pada Secure Mode; demo
                          tersedia                hanya untuk
                                                  development/demo
                                                  terkontrol

  Dashboard               Statistik pasien,       Tambahkan aktivitas
                          pemeriksaan, dokumen,   keamanan dan shortcut
                          pemeriksaan terbaru     yang relevan

  Pasien                  Tambah pasien, nomor    Perbaiki filter,
                          otomatis, pencarian,    pagination, dan
                          profil                  validasi

  Riwayat pemeriksaan     Laboratorium, resep,    Terapkan alur tambah,
                          catatan pemeriksaan     lihat, edit sesuai
                                                  izin, dan audit

  Dokumen                 Upload maksimal 5 MB,   Audit algoritma file,
                          penyimpanan             format paket,
                          terenkripsi, unduh asli pengelolaan kunci, dan
                          atau `.rsa`             integritas

  Citra medis             Upload, preview, LSB    Enkripsi pesan sebelum
                          embed dan extract       disisipkan dan
                                                  tampilkan hasil
                                                  ekstraksi

  Catatan Lama            Membaca catatan tanpa   Tambahkan status
                          profil dan              pengaitan dan riwayat
                          menghubungkannya ke     tindakan
                          pasien                  

  Keamanan & Audit        Rantai audit, hash,     Validasi rantai,
                          detail blok, pencocokan deteksi manipulasi, dan
                          `.rsa`, ekstraksi PNG   penjelasan hasil
                                                  pemeriksaan

  Cryptography Lab        Belum disebut sebagai   Sediakan simulasi
                          fitur aktif; merupakan  algoritma untuk
                          usulan                  demonstrasi akademik
  -----------------------------------------------------------------------

## 3. Pengguna dan Hak Akses

### 3.1 Tenaga Medis

Pengguna utama aplikasi. Dapat mengakses pasien dan rekam medis sesuai
kewenangan akun.

Hak akses yang disarankan:

-   Melihat daftar pasien.
-   Menambahkan pasien.
-   Melihat profil dan riwayat pasien.
-   Menambahkan catatan pemeriksaan, hasil laboratorium, dan resep.
-   Mengunggah dokumen dan citra medis.
-   Melakukan dekripsi jika memiliki izin.
-   Melihat aktivitas dan status integritas sesuai hak akses.

### 3.2 Administrator Sistem --- Usulan

Jika aplikasi membutuhkan pengelola terpisah, sediakan peran
administrator untuk:

-   Mengelola akun tenaga medis.
-   Mengaktifkan atau menonaktifkan akun.
-   Mengelola kebijakan autentikasi.
-   Memeriksa status perangkat dongle.
-   Melihat audit keamanan sistem.

Administrator tidak otomatis memperoleh hak membaca isi rekam medis. Hak
akses data medis harus ditetapkan secara eksplisit.

### 3.3 Aturan Otorisasi

-   Terapkan prinsip *least privilege*.
-   Backend FastAPI wajib memeriksa hak akses pada setiap endpoint
    sensitif.
-   Menyembunyikan tombol di frontend bukan pengganti pemeriksaan
    otorisasi backend.
-   Setiap akses, perubahan, ekspor, dan dekripsi data sensitif dicatat
    dalam audit log.
-   Sesi harus berakhir saat logout, kedaluwarsa, atau dicabut.

------------------------------------------------------------------------

# 4. Spesifikasi Halaman Authentication

## 4.1 Login

**Tujuan:** menjadi pintu masuk tenaga medis ke MediLock.

### Komponen antarmuka

-   Logo dan nama MediLock.
-   Deskripsi singkat: *Secure Medical Record Management System*.
-   Input username.
-   Input password dengan tombol tampil/sembunyikan.
-   Tombol **Masuk**.
-   Tautan **Lupa password?** jika mekanisme pemulihan akun sudah
    disediakan.
-   Indikator koneksi atau status layanan bila diperlukan.

### Perilaku

1.  Pengguna mengisi username dan password.
2.  Frontend mengirim kredensial melalui koneksi HTTPS.
3.  Backend memverifikasi password menggunakan password hashing yang
    sesuai, misalnya Argon2id.
4.  Jika valid, proses berlanjut ke tahap verifikasi wajah dan/atau
    dongle sesuai kebijakan Secure Mode.
5.  Jika tidak valid, tampilkan pesan umum seperti "Username atau
    password tidak valid".

### Validasi dan keamanan

-   Jangan menyimpan password dalam bentuk plaintext.
-   Jangan menampilkan apakah username tertentu terdaftar pada pesan
    kegagalan login.
-   Terapkan pembatasan percobaan login dan jeda sementara jika
    diperlukan.
-   Jangan menyimpan token autentikasi di tempat yang mudah diakses
    JavaScript bila arsitektur dapat menggunakan cookie `HttpOnly`,
    `Secure`, dan `SameSite`.
-   Catat kegagalan login tanpa mencatat password.

### Status UI

-   Default.
-   Sedang memproses.
-   Kredensial tidak valid.
-   Akun dinonaktifkan.
-   Layanan tidak tersedia.
-   Berhasil, lanjut ke verifikasi berikutnya.

## 4.2 Face Verification

**Tujuan:** memverifikasi bahwa orang yang mencoba masuk sesuai dengan
identitas biometrik yang telah didaftarkan.

### Komponen

-   Panel kamera.
-   Frame panduan posisi wajah.
-   Status kamera: belum aktif, aktif, memproses, berhasil, gagal.
-   Tombol mulai/ulangi pemindaian.
-   Petunjuk pencahayaan dan posisi wajah.

### Alur

1.  Pengguna memberikan izin kamera.
2.  Aplikasi menampilkan pratinjau kamera.
3.  Sistem melakukan verifikasi sesuai metode biometrik yang dipilih.
4.  Backend atau komponen tepercaya mengembalikan hasil verifikasi.
5.  Jika valid, lanjut ke pemeriksaan dongle atau dashboard sesuai
    konfigurasi.

### Ketentuan

-   Sediakan alternatif akses yang aman jika kamera tidak tersedia,
    hanya jika kebijakan sistem mengizinkan.
-   Jangan menyimpan frame kamera lebih lama dari yang diperlukan.
-   Lindungi template biometrik; jangan menyimpannya sebagai gambar
    wajah biasa.
-   Untuk penggunaan nyata, evaluasi liveness detection dan risiko
    spoofing.
-   Jangan menganggap tampilan kamera atau pencocokan gambar sederhana
    sebagai autentikasi biometrik yang kuat tanpa pengujian.

## 4.3 USB Dongle Verification

**Tujuan:** memastikan perangkat autentikasi yang sah tersedia sebelum
Secure Mode memberikan akses.

### Komponen

-   Ilustrasi/status perangkat USB.
-   Status: belum terhubung, perangkat terdeteksi, memvalidasi, valid,
    tidak valid.
-   Tombol **Periksa Ulang**.
-   Pesan tindakan yang harus dilakukan pengguna.

### Alur

1.  Pengguna menghubungkan dongle.
2.  Komponen lokal atau layanan pendukung mendeteksi perangkat.
3.  Sistem melakukan validasi kriptografis terhadap kredensial dongle.
4.  Backend memverifikasi hasil challenge-response atau mekanisme
    setara.
5.  Jika valid, sesi Secure Mode dapat dibuat.

### Kebijakan mode

-   **Secure Mode:** dongle wajib dan valid.
-   **Development/Demo Mode:** dapat berjalan tanpa dongle hanya untuk
    lingkungan pengembangan atau demonstrasi yang dibatasi.
-   Mode demo harus terlihat jelas dan tidak boleh diam-diam dianggap
    setara dengan Secure Mode.

### Catatan implementasi

Deteksi keberadaan USB atau nomor seri saja tidak cukup sebagai bukti
autentikasi. Gunakan token/kunci yang dapat membuktikan kepemilikan
rahasia, misalnya challenge-response. Detail implementasi bergantung
pada jenis dongle dan kemampuan perangkat keras.

------------------------------------------------------------------------

# 5. Spesifikasi Main Application

## 5.1 Kerangka Aplikasi

Semua halaman utama menggunakan kerangka yang konsisten:

-   Sidebar navigasi.
-   Topbar.
-   Area konten.
-   Breadcrumb untuk halaman bertingkat.
-   Notifikasi/toast.
-   Menu profil pengguna.

### Sidebar

**Main Menu** - Dashboard - Pasien - Catatan Lama

**Security** - Keamanan & Audit - Cryptography Lab

**General** - Pengaturan - Help Desk - Logout

Menu Cryptography Lab dapat ditampilkan sebagai modul
akademik/administratif dan tidak perlu menjadi bagian dari alur klinis
harian.

### Topbar

-   Search global (jika pencarian lintas modul telah tersedia).
-   Notifikasi.
-   Nama dan peran pengguna.
-   Avatar/menu profil.
-   Status Secure Mode atau status dongle secara ringkas.

## 5.2 Dashboard

**Tujuan:** memberi ringkasan cepat mengenai data dan aktivitas yang
relevan bagi pengguna.

### Ringkasan statistik

-   Total pasien.
-   Total pemeriksaan.
-   Total dokumen.
-   Total citra medis.

Setiap angka harus berasal dari data backend, bukan angka dekoratif.

### Widget aktivitas

-   Grafik jumlah pemeriksaan per periode.
-   Daftar pemeriksaan terbaru.
-   Aktivitas keamanan terbaru, misalnya login, dekripsi, upload, atau
    validasi hash.
-   Shortcut ke tambah pasien dan pencarian pasien.

### Filter

-   Rentang waktu: minggu ini, bulan ini, rentang khusus.
-   Reset filter.

### Interaksi

-   Klik kartu statistik membuka halaman terkait dengan filter yang
    sesuai.
-   Klik pemeriksaan terbaru membuka profil pasien atau detail
    pemeriksaan.
-   Grafik menampilkan tooltip dengan periode dan nilai.
-   Dashboard memiliki loading, empty, dan error state.

### Privasi

Jangan menampilkan detail klinis sensitif di dashboard jika tidak
diperlukan. Gunakan ringkasan minimal.

## 5.3 Patient Management --- Daftar Pasien

**Tujuan:** mengelola identitas dasar pasien dan menemukan pasien dengan
cepat.

### Komponen

-   Judul halaman dan deskripsi.
-   Tombol **Tambah Pasien**.
-   Search berdasarkan nama atau nomor pasien.
-   Filter yang relevan, misalnya jenis kelamin atau tanggal pendaftaran
    jika datanya tersedia.
-   Tabel pasien.
-   Pagination.

### Kolom tabel

-   Nomor rekam medis.
-   Nama pasien.
-   Jenis kelamin.
-   Tanggal lahir atau usia.
-   Tanggal pendaftaran jika tersedia.
-   Aksi: lihat profil dan edit sesuai izin.

### Tambah pasien

Field minimal disesuaikan dengan kebutuhan aplikasi dan kebijakan
institusi, misalnya:

-   Nama lengkap.
-   Tanggal lahir.
-   Jenis kelamin.
-   Nomor kontak/alamat bila memang dibutuhkan.
-   Field identitas tambahan sesuai kebutuhan yang sah.

Nomor pasien dibuat otomatis dan unik, misalnya `MED-000001`.

### Validasi

-   Field wajib tidak boleh kosong.
-   Format tanggal harus valid.
-   Nomor pasien tidak boleh duplikat.
-   Tampilkan konfirmasi sebelum membatalkan form yang sudah diisi.
-   Hindari mengumpulkan data pribadi yang tidak dibutuhkan.

## 5.4 Patient Profile --- Profil Pasien

**Tujuan:** menjadi pusat akses seluruh informasi pasien.

### Header profil

-   Nomor pasien.
-   Nama pasien.
-   Informasi dasar yang diperlukan.
-   Tombol menu tindakan sesuai hak akses.

### Tab profil

1.  **Ringkasan**
    -   Informasi dasar pasien.
    -   Ringkasan jumlah pemeriksaan dan dokumen.
    -   Aktivitas terbaru.
2.  **Riwayat Pemeriksaan**
    -   Daftar catatan pemeriksaan.
    -   Hasil laboratorium.
    -   Resep dokter.
    -   Filter tanggal dan kategori.
3.  **Dokumen**
    -   Daftar dokumen terkait pasien.
    -   Status enkripsi.
    -   Aksi lihat metadata, unduh, atau dekripsi sesuai izin.
4.  **Citra Medis**
    -   Daftar citra.
    -   Preview.
    -   Status pesan tersembunyi jika tersedia.
    -   Aksi sisipkan/ekstrak pesan sesuai izin.

### Aturan

-   Semua data pada tab harus terhubung ke ID pasien yang sama.
-   Jangan mengandalkan nama pasien sebagai kunci relasi.
-   Catatan dan lampiran belum dianggap berada dalam satu kunjungan
    klinis sampai model kunjungan benar-benar dibuat.
-   Jika fitur kunjungan dikembangkan, gunakan `visit_id` sebagai relasi
    eksplisit.

## 5.5 Riwayat Pemeriksaan

**Tujuan:** menyimpan dan membaca catatan pemeriksaan pasien.

### Kategori

-   Hasil Laboratorium.
-   Resep Dokter.
-   Catatan Pemeriksaan.

### Daftar riwayat

Kolom yang disarankan:

-   Tanggal.
-   Kategori.
-   Ringkasan singkat.
-   Pembuat catatan.
-   Status enkripsi.
-   Aksi lihat detail.

### Tambah pemeriksaan

Form menyesuaikan kategori yang dipilih.

**Hasil Laboratorium** - Tanggal pemeriksaan. - Nama/jenis
pemeriksaan. - Hasil. - Satuan dan nilai rujukan jika tersedia. -
Catatan tambahan.

**Resep Dokter** - Tanggal. - Nama obat. - Dosis dan aturan pakai. -
Catatan dokter.

**Catatan Pemeriksaan** - Tanggal. - Keluhan/anamnesis. - Temuan
pemeriksaan. - Kesimpulan/catatan. - Rencana tindak lanjut jika
diperlukan.

### Detail pemeriksaan

-   Tampilkan data setelah otorisasi.
-   Sediakan tampilan plaintext bagi pengguna yang berhak.
-   Sediakan informasi status enkripsi dan metadata teknis secara
    terpisah.
-   Jangan menampilkan ciphertext mentah sebagai pengganti penjelasan
    isi klinis.
-   Catat akses/dekripsi dalam audit log.

## 5.6 Dokumen Pasien

**Tujuan:** menyimpan dokumen medis secara terenkripsi dan mengelolanya
berdasarkan pasien.

### Komponen

-   Area drag-and-drop.
-   Tombol pilih file.
-   Daftar dokumen.
-   Filter tipe/tanggal jika metadata tersedia.
-   Status enkripsi.
-   Aksi detail, unduh asli, unduh terenkripsi, dan dekripsi sesuai
    izin.

### Batasan yang diketahui

Batas upload saat ini adalah maksimal 5 MB. Pertahankan batas ini sampai
ada keputusan teknis untuk mengubahnya.

### Alur upload

1.  Pengguna memilih pasien.
2.  Pengguna memilih file.
3.  Frontend memeriksa tipe dan ukuran awal.
4.  Backend memvalidasi ulang file.
5.  Backend mengenkripsi file.
6.  File terenkripsi disimpan.
7.  Metadata disimpan dan dihubungkan dengan pasien.
8.  Audit event dibuat.

### Metadata yang ditampilkan

-   Nama file.
-   Ukuran.
-   Tanggal upload.
-   Pengunggah.
-   Algoritma/versi format enkripsi jika tersedia.
-   Status integritas.

### Ketentuan keamanan

-   Validasi file dilakukan di backend.
-   Jangan percaya ekstensi file saja.
-   Simpan file di lokasi yang tidak dapat diakses publik secara
    langsung.
-   Unduhan file asli harus melewati otorisasi dan dicatat.
-   Jangan mengirim kunci rahasia ke frontend.

## 5.7 Citra Medis

**Tujuan:** melihat citra medis dan mendemonstrasikan penyisipan pesan
rahasia menggunakan steganografi LSB.

### Komponen

-   Area upload gambar.
-   Preview citra.
-   Informasi nama dan ukuran file.
-   Panel sisipkan pesan.
-   Panel ekstrak pesan.
-   Status proses.

### Alur penyisipan yang direkomendasikan

1.  Pengguna memilih citra.
2.  Pengguna memasukkan pesan.
3.  Pesan dienkripsi terlebih dahulu.
4.  Ciphertext disisipkan ke citra menggunakan LSB.
5.  Sistem menghasilkan gambar stego.
6.  Pengguna dapat menyimpan/mengunduh hasilnya.

### Alur ekstraksi

1.  Pengguna memilih gambar stego.
2.  Sistem mengekstrak payload.
3.  Sistem memvalidasi format payload.
4.  Pengguna yang berwenang melakukan dekripsi.
5.  Sistem menampilkan pesan hasil dekripsi.

### Ketentuan

-   Gunakan format lossless seperti PNG untuk menjaga bit LSB.
-   Jangan memproses ulang gambar dengan kompresi lossy setelah
    penyisipan.
-   Tampilkan pesan jika gambar tidak memiliki payload yang dikenali.
-   Pisahkan preview citra dari panel pesan rahasia.
-   Batasi ukuran file dan kapasitas payload.

## 5.8 Catatan Lama

**Tujuan:** menangani catatan yang sudah ada tetapi belum terhubung ke
profil pasien.

### Daftar

-   ID catatan.
-   Tanggal.
-   Ringkasan yang aman ditampilkan.
-   Status: belum ditautkan atau sudah ditautkan.
-   Aksi lihat dan tautkan.

### Tautkan ke pasien

1.  Pengguna membuka catatan.
2.  Pengguna mencari pasien berdasarkan nomor atau nama.
3.  Sistem menampilkan kandidat pasien.
4.  Pengguna memilih pasien.
5.  Sistem meminta konfirmasi.
6.  Relasi catatan diperbarui.
7.  Aktivitas dicatat dalam audit log.

### Buat pasien baru

Jika pasien belum ada, pengguna dapat membuat profil pasien baru lalu
menghubungkan catatan.

### Pencegahan kesalahan

-   Tampilkan nomor pasien dengan jelas.
-   Jangan hanya mencocokkan nama.
-   Minta konfirmasi sebelum memindahkan relasi.
-   Simpan riwayat siapa yang melakukan pengaitan dan kapan.

------------------------------------------------------------------------

# 6. Spesifikasi Security Workspace

## 6.1 Keamanan & Audit

**Tujuan:** menyediakan tempat untuk memeriksa integritas data, file,
dan aktivitas keamanan.

### Ringkasan keamanan

-   Status validasi rantai audit.
-   Jumlah blok.
-   Waktu pemeriksaan terakhir.
-   Jumlah file yang berhasil diverifikasi jika tersedia.
-   Peringatan jika ditemukan ketidaksesuaian.

### Rantai audit

Setiap blok dapat berisi:

-   Block ID.
-   Timestamp.
-   Jenis aktivitas.
-   Hash data atau referensi data.
-   Previous Hash.
-   Current Hash.

### Aksi

-   Validasi seluruh rantai.
-   Buka detail blok.
-   Periksa hash file `.rsa`.
-   Unduh hasil dekripsi setelah verifikasi dan otorisasi.
-   Lihat log aktivitas.

### Hasil validasi

**Valid** - Semua relasi hash sesuai. - Tidak ditemukan perubahan yang
terdeteksi oleh mekanisme pemeriksaan.

**Invalid** - Tampilkan blok yang bermasalah. - Tampilkan jenis
ketidaksesuaian. - Tampilkan waktu pemeriksaan. - Jangan menyatakan data
aman jika validasi gagal.

### Catatan teknis

Hash chain sederhana membantu mendeteksi perubahan, tetapi tidak
otomatis menjadi blockchain terdistribusi dan tidak membuktikan keaslian
jika penyerang dapat mengubah seluruh rantai serta sumber hash
tepercaya. Untuk penguatan, pertimbangkan HMAC atau tanda tangan digital
dan penyimpanan checkpoint di lokasi terpisah.

## 6.2 Cryptography Lab --- Usulan

**Tujuan:** menyediakan ruang demonstrasi akademik agar dosen dapat
melihat proses algoritma secara langsung tanpa mengubah data pasien
produksi.

### Submenu

1.  Text Encryption.
2.  File Encryption.
3.  Steganography.
4.  Hash Generator/Verifier.
5.  Blockchain Simulator.

### A. Text Encryption

Target demonstrasi:

-   Input plaintext.
-   Pilih proses algoritma yang diizinkan.
-   Tampilkan hasil tahap pertama Vigenere.
-   Tampilkan hasil tahap kedua AES-256-GCM.
-   Tampilkan metadata nonce dan tag secara aman.
-   Tombol dekripsi.
-   Tampilkan hasil plaintext setelah dekripsi berhasil.

Urutan dekripsi harus kebalikan dari urutan enkripsi.

**Peringatan:** Vigenere hanya digunakan sebagai demonstrasi algoritma
klasik dan bukan lapisan keamanan yang layak untuk data medis nyata.
AES-GCM menjadi mekanisme perlindungan modern.

### B. File Encryption

-   Pilih file uji.
-   Tampilkan nama dan ukuran file.
-   Jalankan enkripsi.
-   Tampilkan algoritma dan format paket yang digunakan.
-   Unduh file terenkripsi.
-   Uji dekripsi.
-   Bandingkan hash file asli dan hasil dekripsi.

Jika menggunakan hybrid encryption, pola yang disarankan adalah AES-GCM
untuk isi file dan RSA-OAEP untuk membungkus kunci AES. Jangan
mengenkripsi file besar secara langsung dengan RSA.

### C. Steganography

-   Pilih gambar PNG.
-   Masukkan pesan uji.
-   Enkripsi pesan.
-   Sisipkan payload menggunakan LSB.
-   Unduh gambar stego.
-   Unggah kembali dan ekstrak.
-   Dekripsi payload.
-   Tampilkan hasil dan status.

### D. Hash Generator/Verifier

-   Input teks atau unggah file.
-   Hitung SHA-256.
-   Simpan/salin hasil hash.
-   Bandingkan dengan hash pembanding.
-   Tampilkan cocok/tidak cocok.

### E. Blockchain Simulator

-   Buat blok contoh.
-   Tampilkan previous hash dan current hash.
-   Tambahkan blok berikutnya.
-   Ubah data contoh untuk simulasi.
-   Jalankan validasi.
-   Tampilkan blok yang terdeteksi tidak valid.

Gunakan data simulasi, bukan rekam medis asli.

## 6.3 Pengaturan

### Profil

-   Nama pengguna.
-   Nama tenaga medis.
-   Peran.
-   Informasi akun yang boleh ditampilkan.

### Keamanan

-   Ubah password.
-   Kelola sesi/perangkat.
-   Status autentikasi.
-   Status dongle.
-   Informasi metode autentikasi.

### Preferensi

-   Tema terang.
-   Bahasa.
-   Preferensi notifikasi.

Jangan sediakan kontrol yang belum didukung backend. Setiap pengaturan
harus benar-benar menyimpan perubahan atau ditandai belum tersedia.

## 6.4 Help Desk

-   Panduan penggunaan.
-   Panduan login dan dongle.
-   Panduan pengelolaan pasien.
-   Panduan enkripsi/dekripsi.
-   FAQ.
-   Informasi versi aplikasi.
-   Kontak bantuan institusi jika tersedia.

------------------------------------------------------------------------

# 7. Notifikasi, Dialog, dan Kondisi UI

Setiap halaman harus memiliki empat kondisi dasar:

1.  **Loading:** tampilkan skeleton atau indikator proses.
2.  **Empty:** jelaskan bahwa belum ada data dan berikan tindakan yang
    relevan.
3.  **Error:** tampilkan pesan yang dapat dipahami dan opsi mencoba
    kembali.
4.  **Success:** tampilkan konfirmasi tindakan yang berhasil.

### Dialog konfirmasi wajib

Gunakan dialog sebelum:

-   Menghapus atau menonaktifkan data.
-   Mengaitkan catatan lama ke pasien.
-   Melakukan dekripsi atau ekspor data sensitif.
-   Mengubah konfigurasi keamanan.
-   Logout jika ada proses yang belum disimpan.

### Notifikasi keamanan

-   Login berhasil/gagal.
-   Dongle terdeteksi/tidak valid.
-   Verifikasi wajah gagal.
-   Enkripsi berhasil/gagal.
-   Dekripsi berhasil/gagal.
-   File tidak lolos validasi.
-   Hash tidak cocok.
-   Rantai audit tidak valid.

Jangan memasukkan isi rekam medis atau rahasia kriptografi ke dalam
notifikasi.

------------------------------------------------------------------------

# 8. Rekomendasi Struktur Data dan Integrasi

Nama tabel/endpoint berikut adalah rancangan, bukan klaim bahwa struktur
ini sudah ada.

### Entitas yang disarankan

-   `users`
-   `user_biometric_credentials`
-   `usb_credentials`
-   `patients`
-   `medical_records`
-   `medical_documents`
-   `medical_images`
-   `legacy_notes`
-   `audit_events`
-   `audit_blocks`
-   `encryption_key_metadata`

### Prinsip relasi

-   Semua catatan dan lampiran memiliki `patient_id`.
-   Gunakan ID unik, bukan nama, sebagai relasi.
-   Jika fitur kunjungan ditambahkan, buat entitas `visits` dan
    relasikan catatan/lampiran menggunakan `visit_id`.
-   Metadata kunci boleh disimpan, tetapi material kunci rahasia harus
    dipisahkan dari database aplikasi.
-   Catat versi algoritma dan versi format ciphertext agar data lama
    tetap dapat didekripsi setelah pembaruan.

### Contoh kelompok endpoint

Endpoint berikut hanya usulan penamaan:

  ------------------------------------------------------------------------------
  Kelompok                            Contoh endpoint
  ----------------------------------- ------------------------------------------
  Auth                                `POST /auth/login`,
                                      `POST /auth/face/verify`,
                                      `POST /auth/dongle/verify`

  Dashboard                           `GET /dashboard/summary`,
                                      `GET /dashboard/recent-activity`

  Pasien                              `GET /patients`, `POST /patients`,
                                      `GET /patients/{id}`

  Pemeriksaan                         `GET /patients/{id}/records`,
                                      `POST /patients/{id}/records`

  Dokumen                             `POST /patients/{id}/documents`,
                                      `GET /documents/{id}/download`

  Citra                               `POST /patients/{id}/images`,
                                      `POST /images/{id}/steganography/embed`,
                                      `POST /images/extract`

  Catatan lama                        `GET /legacy-notes`,
                                      `POST /legacy-notes/{id}/link`

  Audit                               `GET /audit/chain`, `POST /audit/verify`,
                                      `POST /audit/files/verify`

  Lab                                 `POST /crypto-lab/text/encrypt`,
                                      `POST /crypto-lab/text/decrypt`
  ------------------------------------------------------------------------------

Endpoint sensitif wajib menggunakan autentikasi, otorisasi, validasi
input, dan pencatatan audit.

------------------------------------------------------------------------

# 9. Kriteria Penerimaan / Acceptance Criteria

  -----------------------------------------------------------------------
  Modul                               Kriteria selesai
  ----------------------------------- -----------------------------------
  Login                               Kredensial benar dapat melanjutkan
                                      autentikasi; kredensial salah
                                      ditolak

  Face verification                   Hasil verifikasi valid/gagal
                                      ditangani dengan benar

  Dongle                              Secure Mode menolak akses tanpa
                                      kredensial dongle valid

  Dashboard                           Statistik berasal dari backend dan
                                      dapat difilter

  Pasien                              Nomor pasien unik; pencarian dan
                                      profil berfungsi

  Riwayat                             Catatan dapat ditambah dan dibaca
                                      oleh pengguna berwenang

  Dokumen                             Upload divalidasi, dienkripsi, dan
                                      dapat didekripsi secara benar

  Database                            Field sensitif tersimpan sebagai
                                      ciphertext; kunci tidak disimpan
                                      bersama ciphertext

  Citra                               Pesan dapat disisipkan dan
                                      diekstrak dari PNG yang didukung

  Catatan Lama                        Catatan dapat dihubungkan ke pasien
                                      yang benar dan tercatat di audit

  Audit                               Perubahan pada data/rantai yang
                                      diuji dapat terdeteksi

  Cryptography Lab                    Proses enkripsi dan dekripsi dapat
                                      didemonstrasikan dengan data uji
  -----------------------------------------------------------------------

## 10. Urutan Implementasi

### Tahap 1 --- Audit dan pemetaan

-   Petakan halaman React dan endpoint FastAPI yang sudah ada.
-   Identifikasi algoritma file yang sebenarnya.
-   Periksa implementasi enkripsi database dan pengelolaan kunci.
-   Periksa mekanisme dongle dan autentikasi wajah.
-   Buat daftar fitur yang sudah berjalan dan yang belum.

### Tahap 2 --- Design dan kerangka UI

-   Terapkan design system.
-   Buat sidebar, topbar, tabel, form, modal, dan notifikasi.
-   Bangun ulang halaman login.
-   Pastikan navigasi tidak mengubah fungsi backend.

### Tahap 3 --- Alur pasien dan rekam medis

-   Dashboard.
-   Daftar pasien.
-   Profil pasien.
-   Riwayat pemeriksaan.
-   Dokumen.
-   Citra medis.
-   Catatan Lama.

### Tahap 4 --- Penguatan keamanan

-   Secure Mode dengan dongle wajib.
-   Penguatan sesi dan otorisasi.
-   Audit enkripsi file.
-   Audit enkripsi database.
-   Penguatan validasi rantai audit.

### Tahap 5 --- Cryptography Lab

-   Text encryption.
-   File encryption.
-   Steganography.
-   Hash verification.
-   Blockchain simulation.

### Tahap 6 --- Pengujian dan demonstrasi

-   Uji login valid dan tidak valid.
-   Uji dongle terpasang/tidak terpasang.
-   Uji enkripsi dan dekripsi.
-   Uji manipulasi ciphertext.
-   Uji ekstraksi steganografi.
-   Uji manipulasi hash chain.
-   Pastikan seluruh demo menggunakan data sintetis.

------------------------------------------------------------------------

## 11. Batasan dan Hal yang Belum Diputuskan

Hal berikut harus diperiksa atau disepakati sebelum implementasi:

1.  Algoritma dan library enkripsi file yang saat ini digunakan.
2.  Jenis dongle USB dan dukungan challenge-response.
3.  Metode face verification dan apakah sudah mendukung liveness
    detection.
4.  Jenis database yang digunakan.
5.  Pengelolaan, backup, rotasi, dan pemulihan kunci enkripsi.
6.  Apakah aplikasi memiliki peran administrator terpisah.
7.  Apakah catatan dan lampiran akan dikelompokkan ke dalam satu
    kunjungan.
8.  Kebijakan retensi, ekspor, dan penghapusan rekam medis.

**Catatan akhir:** dokumen ini menjadi acuan pengembangan fitur. Jangan
menghapus atau mengganti implementasi yang sudah berjalan sebelum audit
kode, pengujian regresi, dan rencana migrasi disiapkan.
