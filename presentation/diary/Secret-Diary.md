# Catatan Pembicara — Secret Diary

Rio Prasetio — 123240136

Naufal Alwi Rizqillah — 123240215

Target: 10–15 menit, di luar demo panjang.
Saran pembagian: Rio slide 1–7; Naufal slide 8–14.

## 01. Judul

Perkenalkan anggota kelompok dan aplikasi Secret Diary. Presentasi membahas integrasi konsep autentikasi, enkripsi, steganografi, serta pemeriksaan integritas. Sebutkan sejak awal bahwa ini implementasi untuk pembelajaran, bukan produk keamanan produksi. Target presentasi sekitar 10–15 menit di luar demo panjang.

Rujukan: README.md; source aplikasi.

## 02. Latar belakang

Pisahkan tiga kebutuhan: autentikasi membatasi siapa yang boleh masuk, enkripsi menjaga kerahasiaan isi, dan pemeriksaan integritas mengungkap perubahan pada data tercatat. Menyembunyikan pesan lewat steganografi adalah kebutuhan berbeda: menyamarkan keberadaan pesan, bukan menggantikan enkripsi. Tidak ada klaim bahwa satu mekanisme menyelesaikan semua ancaman.

Rujukan: README.md; docs/SUPER_ENCRYPTION.md; docs/BLOCKCHAIN_POW.md.

## 03. Tujuan dan fitur

Berikan ringkasan fitur tanpa membacakan seluruh daftar. Jelaskan bahwa setiap akun mempunyai data, profil wajah, dan pasangan kunci RSA sendiri. Pemisahan akun adalah kontrol aplikasi, bukan enkripsi seluruh database. Demonstrasi selanjutnya menunjukkan bagaimana setiap konsep dipakai pada fungsi yang berbeda.

Rujukan: README.md; diary_app.py.

## 04. Arsitektur

Terangkan alur dari GUI ke modul dan penyimpanan. Algoritma Vigenere, LFSR, dan steganografi masih berada di aplikasi utama; diagram ini menyederhanakan dependensi utama, bukan menyatakan semua algoritma telah dipindah. OpenCV dan NumPy menangani wajah, Pillow menangani gambar, dan SQLite menyimpan akun, entri, serta blok.

Rujukan: diary_app.py; diary_storage.py; rsa_files.py; face_auth.py; requirements.txt.

## 05. Autentikasi

Password tidak disimpan sebagai plaintext. Implementasi memakai PBKDF2-HMAC-SHA256 dengan 100.000 iterasi dan salt 16 byte yang dihasilkan saat registrasi. Pemeriksaan dongle berbasis isi file, bukan identitas hardware unik; file dapat disalin. Konfigurasi normal mewajibkan dongle, sedangkan run_demo.py sengaja menyediakan pengecualian testing. Jangan menyebut dongle ini tahan penyalinan atau mustahil dibypass karena kontrolnya berada di sisi klien.

Rujukan: diary_app.hash_password; diary_app.cek_dongle; App.login; App._monitor_dongle; run_demo.py.

## 06. Biometrik

YuNet mendeteksi tepat satu wajah yang memenuhi syarat, lalu SFace membentuk embedding setelah alignment. Profil terdiri dari 12 sampel konsisten; verifikasi membutuhkan minimal 8 kecocokan berjarak waktu yang membentang minimal 2 detik. Skor cosine dibandingkan dengan centroid profil. Threshold 0,5 adalah titik awal yang belum dikalibrasi pada populasi pengguna ini, bukan akurasi 50 persen. Penolakan wajah teman perlu diuji langsung; penambahan frame bukan pengganti kualitas model dan kalibrasi. Foto/video tetap menjadi ancaman tanpa liveness.

Rujukan: face_auth.py; docs/FACE_AUTH.md; https://docs.opencv.org/4.x/d0/dd4/tutorial_dnn_face.html

## 07. Super encryption

Jelaskan Vigenere versi byte modulo 256, bukan hanya alfabet A–Z. LFSR menghasilkan keystream 16-bit yang di-XOR dengan hasil Vigenere. Base64 hanya mengemas byte agar bisa disimpan sebagai teks. Dekripsi melakukan Base64 decode, XOR keystream yang sama, lalu pengurangan Vigenere. Algoritma ini demonstrasi klasik/stream cipher sederhana; LFSR bukan CSPRNG dan penggunaan ulang seed tanpa nonce membatasi keamanan.

Rujukan: diary_app.vigenere_enc; lfsr_keystream; _lfsr_xor; super_encrypt; super_decrypt; docs/SUPER_ENCRYPTION.md.

## 08. Penyimpanan diary

SQLite masih menyimpan metadata seperti user_id dan tanggal secara terbuka. Kerahasiaan yang diterapkan mencakup judul dan isi. Fungsi save_entry menyimpan entri dan event entry2 dalam satu transaksi BEGIN IMMEDIATE. Event baru mengikat ID, pemilik, waktu, dan hash atas array JSON judul/isi ciphertext. Ketika penyisipan blok gagal, baris entri juga dibatalkan. Ini atomicity di satu database, berbeda dari transaksi lintas file dan database yang tidak sepenuhnya atomik saat listrik padam.

Rujukan: diary_storage.save_entry; diary_storage._transaction; App.simpan_entri; docs/DATABASE_ENCRYPTION.md.

## 09. RSA dan RSA2

Rumus pada slide adalah prinsip RSA; implementasi dekripsi memakai CRT untuk mempercepat. Ukuran modulus yang ditargetkan adalah 1024-bit. RSA2 menambahkan identitas kunci, panjang asli, dan hash plaintext pada header 76 byte. Ia mendeteksi kerusakan tidak sengaja, truncation, struktur salah, dan kunci berbeda. Checksum tidak ditandatangani: pihak yang memegang public key dapat membuat file pengganti. Tidak ada OAEP, sehingga jangan menyebutnya format enkripsi aman untuk produksi. RSAF lama dibaca dengan validasi struktural tetapi tidak mempunyai checksum.

Rujukan: rsa_files.py; docs/RSA.md; docs/FILE_ENCRYPTION.md.

## 10. Steganografi

Contoh biner di kiri adalah ilustrasi satu kanal, bukan foto atau hasil pengukuran. Mengganti LSB dari nol menjadi satu mengubah nilai kanal sebesar satu. Implementasi mengonversi gambar ke RGB, menyimpan panjang payload pada 32 bit pertama, lalu payload. Ekstraksi membaca panjang, mengambil byte, dan mendekripsi menggunakan password akun. Kapasitas payload byte adalah floor((3WH - 32)/8). Jangan menyimpan hasil sebagai JPEG atau mengubah ukuran gambar karena payload bisa rusak.

Rujukan: diary_app.stego_embed; stego_extract; App.sisip; App.ekstrak; docs/STEGANOGRAFI_LSB.md.

## 11. Blockchain

Setiap hash mengikat indeks, timestamp blok, data, prev_hash, dan nonce. Difficulty tiga nol adalah demonstrasi ringan, bukan bukti bahwa penulisan ulang mustahil. Event entry2 melindungi metadata dan ciphertext, sementara file2 menyimpan path absolut dan hash file. Verifikator mendeteksi chain kosong, genesis salah, index gap, entri orphan, dan aset tidak cocok. Event legacy masih dibaca tanpa mengubah hash lamanya. Tanpa checkpoint eksternal, beberapa penghapusan ekor atau penulisan ulang riwayat penuh tidak dapat diketahui. Pemindahan file2 dari lokasi tercatat menyebabkan verifikasi gagal/belum lengkap.

Rujukan: diary_storage.block_hash; save_entry; file_event; verify_chain; docs/BLOCKCHAIN_POW.md.

## 12. Pengujian

Angka 146 diperoleh dari menjalankan ulang suite saat deck dibuat; tidak ada persentase akurasi biometrik yang diukur. Tes memakai database in-memory dan direktori sementara, bukan diary pribadi. Sebagian kamera/GUI dimock untuk menguji logika dan jalur gagal. Uji gabungan menggunakan algoritma keygen aplikasi, enkripsi/dekripsi, penyimpanan entri, dan file di luar folder proyek. Pengujian hardware, usability, dan false acceptance/false rejection pada manusia tetap harus dilakukan langsung.

Rujukan: tests/; hasil python -B -m unittest discover -s tests (146 tests, OK).

## 13. Demo

Gunakan python diary_app.py untuk membuktikan dongle wajib pada mode normal; run_demo.py tidak boleh dipakai sebagai bukti kewajiban flashdisk. Siapkan data dummy agar tidak menampilkan isi diary atau private key pribadi. Untuk hasil dekripsi gunakan nama baru karena aplikasi menolak overwrite. Jika ingin menunjukkan file diubah, siapkan aset disposable lalu tunjukkan bahwa verifikasi berubah menjadi gagal; jangan merusak database yang dipakai sehari-hari. Pencabutan dongle memicu logout pada interval monitor berikutnya, bukan selalu instan.

Rujukan: README.md; App.login; App.enkripsi_file; App.dekripsi_file; App._monitor_dongle; App.cek_chain.

## 14. Kesimpulan

Tutup dengan tiga kontribusi utama: autentikasi berlapis, perlindungan isi melalui enkripsi, dan deteksi perubahan aset tercatat. Keandalan transaksi dan penolakan file rusak telah diperbaiki dan diuji. Hindari kesimpulan '100 persen aman': OAEP, algoritma simetris modern yang terautentikasi, perlindungan kunci at-rest, liveness, serta evaluasi pengguna nyata adalah arah pengembangan. Jika diminta menjelaskan kesesuaian rubrik, cocokkan dengan instruksi dosen; deck ini berdasarkan implementasi, bukan rubrik yang belum diberikan.

Rujukan: README.md bagian Catatan Keamanan; docs/RSA.md; docs/FACE_AUTH.md; docs/BLOCKCHAIN_POW.md.