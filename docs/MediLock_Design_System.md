# MediLock --- Design System

> **Produk:** MediLock --- Secure Medical Record Management System\
> **Arah visual:** Modern Healthcare SaaS\
> **Karakter:** Professional, calm, precise, trustworthy, minimal\
> **Mockup:** [Tampilan klinis MediLock](ui_reference/medilock-clinical-screens.png)\
> **Referensi visual:** Dashboard SaaS putih dengan aksen hijau emerald,
> sidebar sederhana, kartu ringkas, tabel bersih, dan grafik yang
> fungsional.

------------------------------------------------------------------------

## 1. Prinsip Desain

MediLock harus terasa seperti perangkat lunak profesional untuk tenaga
medis, bukan landing page promosi dan bukan dashboard dekoratif.

Prinsip yang digunakan:

1.  **Clarity first** --- informasi penting mudah ditemukan.
2.  **Security without noise** --- keamanan terlihat melalui status dan
    umpan balik yang jelas, bukan ornamen berlebihan.
3.  **Data readability** --- tabel, angka, tanggal, dan status mudah
    dipindai.
4.  **Consistency** --- komponen yang sama memiliki bentuk dan perilaku
    yang sama.
5.  **Purposeful color** --- warna digunakan untuk hierarki dan status,
    bukan dekorasi.
6.  **Accessible interaction** --- kontrol memiliki label, fokus
    keyboard, dan kontras yang memadai.
7.  **Clinical restraint** --- hindari warna mencolok dan elemen yang
    membuat data medis sulit dibaca.

## 2. Identitas Visual

### Nama dan tagline

**MediLock**\
*Secure Medical Record Management System*

Tagline opsional untuk halaman login:

**Secure. Private. Trusted.**

### Logo

Arah logo:

-   Simbol perisai atau bentuk geometris sederhana.
-   Elemen plus medis dapat digunakan secara minimal.
-   Hindari detail kecil yang sulit terbaca pada ukuran 24--32 px.
-   Gunakan wordmark MediLock dengan bobot medium/semibold.
-   Logo harus tetap jelas pada latar putih dan hijau gelap.

Jangan menggunakan simbol yang terlalu mirip dengan logo institusi
kesehatan tertentu tanpa izin.

## 3. Color Tokens

Gunakan warna sebagai design token agar mudah diubah secara konsisten.

### 3.1 Brand

  Token         Hex         Penggunaan
  ------------- ----------- --------------------------------
  `brand-950`   `#063F32`   Hover/area brand paling gelap
  `brand-900`   `#075441`   Sidebar gelap atau panel login
  `brand-800`   `#086B50`   Primary brand
  `brand-700`   `#0B7D5D`   Hover primary
  `brand-600`   `#11936D`   Aksen dan grafik
  `brand-100`   `#DDF3EA`   Background highlight
  `brand-50`    `#EFF9F4`   Surface lembut

### 3.2 Neutral

  Token           Hex         Penggunaan
  --------------- ----------- ----------------------------
  `neutral-950`   `#17211D`   Teks utama
  `neutral-800`   `#34413B`   Teks sekunder kuat
  `neutral-600`   `#66736C`   Teks sekunder
  `neutral-500`   `#849089`   Placeholder dan ikon pasif
  `neutral-300`   `#D9E0DC`   Border
  `neutral-200`   `#E8EDEA`   Divider
  `neutral-100`   `#F2F5F3`   Surface sekunder
  `neutral-50`    `#F7F9F8`   Background aplikasi
  `white`         `#FFFFFF`   Card dan panel

### 3.3 Semantic

  Token           Hex         Penggunaan
  --------------- ----------- --------------------------
  `success-700`   `#16734D`   Status berhasil
  `success-100`   `#E3F4EA`   Background sukses
  `warning-700`   `#9A650D`   Status peringatan
  `warning-100`   `#FFF3D6`   Background peringatan
  `danger-700`    `#B42332`   Error atau akses ditolak
  `danger-100`    `#FDEBEC`   Background error
  `info-700`      `#245F9E`   Informasi
  `info-100`      `#EAF2FC`   Background informasi

### 3.4 Aturan penggunaan warna

-   Primary action menggunakan `brand-800`.
-   Hover primary menggunakan `brand-700`.
-   Teks utama menggunakan `neutral-950`.
-   Background aplikasi menggunakan `neutral-50`.
-   Card menggunakan putih.
-   Border menggunakan `neutral-200` atau `neutral-300`.
-   Warna status selalu disertai label atau ikon; jangan mengandalkan
    warna saja.
-   Jangan menggunakan gradient pada semua kartu.
-   Jangan menjadikan seluruh halaman hijau.

## 4. Typography

### Font utama

Gunakan **Inter**. Alternatif: **Plus Jakarta Sans**.

  Elemen            Ukuran desktop   Weight   Line height
  --------------- ---------------- -------- -------------
  Page title             24--28 px      600          1.25
  Section title          18--20 px      600          1.35
  Card title             14--16 px      600           1.4
  Body                       14 px      400           1.5
  Secondary                  13 px      400           1.5
  Table header           12--13 px      600           1.4
  Caption                    12 px      400          1.45
  KPI value              26--32 px      600          1.15

### Aturan tipografi

-   Gunakan sentence case, bukan ALL CAPS untuk semua judul.
-   Hindari terlalu banyak variasi font weight.
-   Angka statistik gunakan tabular numerals jika tersedia.
-   Label form harus tetap terlihat meskipun input sudah terisi.
-   Gunakan teks sekunder untuk metadata, bukan untuk informasi penting.

## 5. Layout dan Grid

### Target utama

-   Desktop: `1440 × 900 px`.
-   Minimum desktop yang didukung: `1280 px`.
-   Tablet: layout sidebar dapat diciutkan.
-   Mobile: gunakan navigasi yang sesuai; jangan memaksa tabel desktop
    tampil utuh tanpa adaptasi.

### Struktur aplikasi

  Area                     Ukuran rekomendasi
  ---------------------- --------------------
  Sidebar expanded                     232 px
  Sidebar collapsed                     72 px
  Topbar                            64--72 px
  Main content padding              28--32 px
  Content max width                   1440 px
  Grid gap                          16--24 px

### Grid

-   KPI dashboard: 4 kolom pada desktop lebar.
-   Panel dashboard: 2 kolom dengan proporsi sesuai konten.
-   Form: satu atau dua kolom sesuai jumlah field.
-   Tabel: gunakan lebar penuh area konten.
-   Pada layar lebih sempit, turunkan jumlah kolom secara bertahap.

### Spacing scale

Gunakan kelipatan 4 px:

  Token          Nilai
  ------------ -------
  `space-1`       4 px
  `space-2`       8 px
  `space-3`      12 px
  `space-4`      16 px
  `space-5`      20 px
  `space-6`      24 px
  `space-8`      32 px
  `space-10`     40 px
  `space-12`     48 px
  `space-16`     64 px

## 6. Radius, Border, dan Shadow

### Radius

  Token              Nilai Penggunaan
  --------------- -------- -------------------------------
  `radius-sm`         6 px Badge kecil, elemen kompak
  `radius-md`         8 px Input, tombol, menu
  `radius-lg`        12 px Card dan panel
  `radius-xl`        16 px Modal besar atau panel khusus
  `radius-full`     999 px Avatar dan indikator bulat

Hindari membuat semua komponen berbentuk pill.

### Border

-   Border default: `1px solid #E8EDEA`.
-   Border input: `1px solid #D9E0DC`.
-   Focus border: `#0B7D5D`.
-   Hindari border tebal pada semua kartu.

### Shadow

Gunakan shadow sangat halus dan hanya bila diperlukan.

-   Card: `0 1px 2px rgba(16, 24, 20, 0.04)`.
-   Dropdown/modal: `0 8px 24px rgba(16, 24, 20, 0.10)`.
-   Jangan menggunakan shadow gelap besar pada setiap komponen.

## 7. Iconography

Gunakan **Lucide React** secara konsisten.

Rekomendasi ikon:

  Fungsi         Ikon
  -------------- -------------------
  Dashboard      `LayoutDashboard`
  Pasien         `Users`
  Catatan lama   `History`
  Pemeriksaan    `ClipboardList`
  Dokumen        `FileText`
  Citra medis    `Image`
  Keamanan       `ShieldCheck`
  Enkripsi       `LockKeyhole`
  Audit          `FileCheck2`
  Blockchain     `Blocks`
  Pengaturan     `Settings`
  Bantuan        `CircleHelp`
  Logout         `LogOut`
  Search         `Search`
  Notifikasi     `Bell`

### Aturan ikon

-   Ukuran umum: 18--20 px.
-   Ikon sidebar: 18 px.
-   Ikon dalam tombol: 16--18 px.
-   Gunakan stroke weight bawaan yang konsisten.
-   Ikon dekoratif tidak boleh menggantikan label kontrol penting.

## 8. App Shell

### 8.1 Sidebar

**Lebar:** 232 px pada desktop.

Susunan:

**Brand** - Logo MediLock. - Nama MediLock.

**Main Menu** - Dashboard. - Pasien. - Catatan Lama.

**Security** - Keamanan & Audit. - Cryptography Lab.

**General** - Pengaturan. - Help Desk. - Logout.

### Tampilan

-   Background putih.
-   Border kanan tipis.
-   Menu default tanpa background mencolok.
-   Menu aktif memakai background `brand-800`, teks putih, dan radius 8
    px.
-   Hover menggunakan `brand-50`.
-   Sidebar dapat diciutkan pada layar yang lebih kecil.

### 8.2 Topbar

Isi:

-   Search global.
-   Notifikasi.
-   Status keamanan/dongle jika relevan.
-   Avatar.
-   Nama pengguna dan peran.
-   Menu akun.

Topbar memiliki background putih dan border bawah tipis. Hindari
menumpuk terlalu banyak ikon.

### 8.3 Content Header

Setiap halaman utama memiliki:

-   Breadcrumb bila halaman bertingkat.
-   Page title.
-   Deskripsi singkat.
-   Primary action di sisi kanan jika diperlukan.
-   Filter di area yang relevan.

Contoh:

``` text
Pasien
Kelola data pasien dan akses rekam medis.

[Search pasien...]                 [+ Tambah Pasien]
```

## 9. Component Specification

### 9.1 Button

  Jenis         Tampilan                         Penggunaan
  ------------- -------------------------------- -------------------
  Primary       Background emerald, teks putih   Aksi utama
  Secondary     Putih, border netral             Aksi pendamping
  Ghost         Tanpa background                 Aksi ringan
  Danger        Merah                            Aksi destruktif
  Icon button   Ikon dengan area klik memadai    Aksi tabel/topbar

Spesifikasi:

-   Tinggi default: 40 px.
-   Padding horizontal: 14--16 px.
-   Radius: 8 px.
-   Focus ring terlihat.
-   Loading state menonaktifkan klik berulang.
-   Tombol destruktif harus memiliki konfirmasi jika dampaknya besar.

### 9.2 Input

-   Tinggi default: 40 px.
-   Label berada di atas input.
-   Placeholder hanya berupa contoh, bukan pengganti label.
-   Border netral.
-   Focus ring emerald.
-   Error message berada tepat di bawah input.
-   Input password memiliki kontrol tampil/sembunyikan.

### 9.3 Select dan Date Picker

-   Gunakan gaya visual sama dengan input.
-   Tampilkan label.
-   Tampilkan nilai terpilih dengan jelas.
-   Validasi dan error state konsisten.
-   Date picker mengikuti format tanggal yang digunakan aplikasi.

### 9.4 Card

-   Background putih.
-   Border netral tipis.
-   Radius 12 px.
-   Padding 16--20 px.
-   Shadow sangat ringan atau tanpa shadow.
-   Judul dan metadata memiliki hierarki jelas.

### 9.5 KPI Card

Isi:

-   Label metrik.
-   Nilai utama.
-   Ikon kecil opsional.
-   Perbandingan periode hanya jika data pembanding benar-benar
    tersedia.
-   Klik hanya jika kartu memang mengarah ke halaman detail.

Jangan menampilkan persentase kenaikan/penurunan palsu atau angka contoh
di produksi.

### 9.6 Table

-   Header dengan background `neutral-50`.
-   Tinggi baris sekitar 48--56 px.
-   Teks rata kiri, angka dapat rata kanan.
-   Border horizontal tipis.
-   Hover row sangat lembut.
-   Aksi diletakkan di kolom paling kanan.
-   Pagination di bagian bawah.
-   Tampilkan empty state ketika data kosong.

Untuk tabel pasien dan dokumen, jangan memadatkan terlalu banyak
informasi ke satu baris.

### 9.7 Tabs

-   Gunakan untuk bagian dalam profil pasien.
-   Tab aktif menggunakan teks emerald dan indikator bawah atau
    background lembut.
-   Jangan menggunakan terlalu banyak tab dalam satu baris; jika banyak,
    gunakan subnavigasi.

### 9.8 Badge / Status

Status standar:

  Status           Warna
  ---------------- ---------
  Terenkripsi      Success
  Valid            Success
  Menunggu         Warning
  Perlu tindakan   Warning
  Tidak valid      Danger
  Gagal            Danger
  Informasi        Info

Setiap badge menggunakan label teks. Jangan hanya menampilkan titik
warna tanpa keterangan.

### 9.9 Modal dan Dialog

Gunakan untuk:

-   Tambah/edit pasien.
-   Konfirmasi pengaitan catatan.
-   Konfirmasi aksi destruktif.
-   Detail metadata.
-   Konfirmasi proses sensitif.

Aturan:

-   Judul jelas.
-   Deskripsi dampak tindakan.
-   Tombol utama dan sekunder dibedakan.
-   Tombol tutup tersedia.
-   Fokus keyboard tetap berada di modal saat terbuka.
-   Jangan menggunakan modal untuk form panjang; gunakan halaman khusus.

### 9.10 Toast / Notification

-   Success: tindakan berhasil.
-   Error: tindakan gagal dan langkah berikutnya.
-   Warning: tindakan membutuhkan perhatian.
-   Info: informasi proses.

Toast tidak boleh menjadi satu-satunya tempat untuk menampilkan error
penting yang harus diperbaiki pengguna.

## 10. Page-Level Visual Direction

### 10.1 Login

-   Layout split screen.
-   Panel kiri brand hijau gelap dengan logo dan ilustrasi abstrak/medis
    sederhana.
-   Panel kanan putih dengan form.
-   Form tidak terlalu lebar.
-   Tidak menggunakan ilustrasi stok yang terlalu ramai.
-   Prioritaskan keterbacaan dan rasa aman.

### 10.2 Face Verification

-   Panel kamera sebagai fokus.
-   Frame pemindaian sederhana.
-   Status proses terlihat jelas.
-   Petunjuk singkat di bawah kamera.
-   Hindari animasi sci-fi atau efek neon.

### 10.3 USB Verification

-   Ilustrasi dongle sederhana.
-   Status perangkat berbentuk langkah/progress.
-   Pesan yang menjelaskan tindakan pengguna.
-   Status valid dan gagal dibedakan dengan jelas.

### 10.4 Dashboard

-   Page header dan filter periode.
-   Empat KPI card.
-   Grafik aktivitas pemeriksaan.
-   Daftar pemeriksaan terbaru.
-   Aktivitas keamanan.
-   Hindari terlalu banyak grafik yang tidak membantu keputusan.

### 10.5 Daftar Pasien

-   Page header.
-   Search dan filter.
-   Tombol tambah pasien.
-   Tabel pasien.
-   Pagination.
-   Empty state yang mengarahkan pengguna menambahkan pasien.

### 10.6 Profil Pasien

-   Header profil dengan nomor pasien.
-   Ringkasan identitas dalam panel ringkas.
-   Tab: Ringkasan, Riwayat Pemeriksaan, Dokumen, Citra Medis.
-   Konten tab memiliki jarak dan hierarki konsisten.

### 10.7 Riwayat Pemeriksaan

-   Filter kategori dan tanggal.
-   Tombol tambah pemeriksaan.
-   Tabel atau daftar riwayat.
-   Detail pemeriksaan ditampilkan dalam panel yang mudah dibaca.
-   Status enkripsi sebagai metadata, bukan elemen yang mendominasi.

### 10.8 Dokumen Pasien

-   Upload zone sederhana.
-   Daftar file berbentuk tabel.
-   Ikon file berdasarkan tipe.
-   Ukuran, tanggal, status enkripsi, dan aksi.
-   Hindari card besar untuk setiap file jika jumlah dokumen banyak.

### 10.9 Citra Medis

-   Area viewer menjadi fokus.
-   Panel detail citra di samping.
-   Panel steganografi dipisahkan dari kontrol viewer.
-   Gunakan background viewer netral agar citra terlihat jelas.
-   Jangan mengubah atau memodifikasi citra asli secara diam-diam.

### 10.10 Catatan Lama

-   Tabel catatan yang belum ditautkan.
-   Status pengaitan jelas.
-   Aksi tautkan mudah ditemukan.
-   Dialog konfirmasi menampilkan nomor pasien tujuan.

### 10.11 Keamanan & Audit

-   Ringkasan status integritas.
-   Rantai blok dalam tampilan yang mudah dibaca.
-   Detail hash menggunakan font monospace dan dapat disalin.
-   Tampilkan waktu pemeriksaan dan hasil validasi.
-   Status gagal harus menonjol tetapi tidak menggunakan alarm visual
    berlebihan.

### 10.12 Cryptography Lab

-   Gunakan tab/submenu algoritma.
-   Area input di kiri dan hasil di kanan pada desktop.
-   Tampilkan urutan proses secara bertahap.
-   Ciphertext menggunakan font monospace dan area scroll.
-   Tombol salin untuk output.
-   Gunakan data contoh/sintetis.
-   Berikan label yang jelas antara demonstrasi algoritma klasik dan
    perlindungan modern.

### 10.13 Settings dan Help Desk

-   Navigasi sekunder di sisi kiri atau tab.
-   Form pengaturan dengan label yang jelas.
-   Status penyimpanan.
-   Help Desk menggunakan daftar topik dan FAQ yang ringkas.

## 11. Data Visualization

### Grafik

Gunakan grafik hanya untuk data yang membantu pengguna.

-   Bar chart: jumlah pemeriksaan per bulan.
-   Line chart: tren aktivitas dalam periode tertentu.
-   Donut chart: komposisi kategori jika proporsinya penting.

### Aturan

-   Warna utama emerald.
-   Gridline lembut.
-   Label sumbu terbaca.
-   Tooltip menampilkan nilai dan periode.
-   Jangan memakai efek 3D.
-   Jangan memakai banyak warna tanpa makna.
-   Sediakan ringkasan teks atau tabel jika grafik tidak cukup
    aksesibel.

## 12. Interaction and Motion

-   Durasi transisi umum: 150--200 ms.
-   Gunakan easing sederhana.
-   Hover state halus.
-   Dropdown dan modal memiliki transisi ringan.
-   Loading menggunakan skeleton atau spinner.
-   Hindari parallax, animasi terus-menerus, dan efek partikel.
-   Hormati preferensi `prefers-reduced-motion`.

## 13. Accessibility

-   Kontras teks mengikuti WCAG AA sebagai target.
-   Semua input memiliki label.
-   Semua tombol memiliki nama aksesibel.
-   Fokus keyboard terlihat.
-   Urutan tab logis.
-   Status tidak disampaikan melalui warna saja.
-   Tabel memiliki struktur header yang benar.
-   Modal mengelola fokus dengan benar.
-   Ukuran target interaksi cukup nyaman.

## 14. Responsive Behavior

### Desktop ≥ 1280 px

-   Sidebar expanded.
-   KPI 4 kolom.
-   Dashboard 2 kolom.
-   Tabel tampil penuh.

### Tablet 768--1279 px

-   Sidebar dapat diciutkan.
-   KPI 2 kolom.
-   Panel dashboard menjadi satu kolom jika diperlukan.
-   Tabel dapat menggunakan horizontal scroll yang jelas.

### Mobile \< 768 px

-   Sidebar menjadi drawer.
-   KPI 1--2 kolom sesuai lebar.
-   Form satu kolom.
-   Tabel berubah menjadi daftar/card ringkas atau menyediakan scroll
    terkontrol.
-   Aksi utama mudah dijangkau.
-   Jangan menyembunyikan status keamanan penting.

## 15. Teknologi UI yang Direkomendasikan

  Kebutuhan        Rekomendasi
  ---------------- ---------------------------
  Framework        React
  Styling          Tailwind CSS
  Komponen dasar   shadcn/ui
  Icon             Lucide React
  Chart            Recharts
  Routing          React Router
  Form             React Hook Form
  Validasi         Zod
  Data fetching    TanStack Query (opsional)

Gunakan komponen yang sudah tersedia di proyek bila setara. Jangan
menambahkan library hanya untuk satu elemen kecil tanpa kebutuhan jelas.

## 16. Contoh CSS Variables

``` css
:root {
  --color-brand-950: #063f32;
  --color-brand-900: #075441;
  --color-brand-800: #086b50;
  --color-brand-700: #0b7d5d;
  --color-brand-600: #11936d;
  --color-brand-100: #ddf3ea;
  --color-brand-50: #eff9f4;

  --color-text-primary: #17211d;
  --color-text-secondary: #66736c;
  --color-border: #e8edea;
  --color-background: #f7f9f8;
  --color-surface: #ffffff;

  --color-success: #16734d;
  --color-warning: #9a650d;
  --color-danger: #b42332;
  --color-info: #245f9e;

  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-xl: 16px;

  --sidebar-width: 232px;
  --topbar-height: 68px;
  --content-padding: 32px;
}
```

## 17. Do and Don't

### Do

-   Gunakan whitespace untuk memisahkan kelompok informasi.
-   Pertahankan hierarki judul, deskripsi, dan aksi.
-   Gunakan satu primary action per area.
-   Gunakan tabel untuk data berulang.
-   Gunakan status badge dengan label.
-   Tampilkan loading, empty, error, dan success state.
-   Pastikan UI konsisten di seluruh halaman.

### Don't

-   Jangan menggunakan gradient pada semua card.
-   Jangan menggunakan glassmorphism sebagai gaya utama.
-   Jangan menambahkan terlalu banyak ikon dekoratif.
-   Jangan menggunakan warna berbeda tanpa makna.
-   Jangan membuat setiap bagian menjadi card terpisah.
-   Jangan menampilkan angka atau grafik dummy di produksi.
-   Jangan membuat tombol yang tidak memiliki aksi.
-   Jangan mengorbankan keterbacaan demi tampilan.
-   Jangan menampilkan data medis sensitif pada halaman ringkasan tanpa
    alasan.

## 18. Definition of Done --- Design System

Design system dianggap siap digunakan ketika:

-   Warna dan typography sudah menjadi token.
-   Sidebar dan topbar konsisten.
-   Button, input, select, card, table, badge, modal, dan toast
    tersedia.
-   Focus, hover, disabled, loading, error, dan success state sudah
    ditentukan.
-   Layout desktop dan tablet sudah diuji.
-   Komponen dapat digunakan ulang tanpa menyalin styling berulang.
-   Tidak ada elemen dekoratif yang mengganggu tugas utama pengguna.

------------------------------------------------------------------------

**Prinsip penutup:** MediLock harus terlihat tenang, presisi, dan dapat
dipercaya. Desain yang baik bukan desain yang paling ramai, melainkan
desain yang membuat tenaga medis memahami data, menemukan tindakan, dan
mengetahui status keamanan tanpa kebingungan.
