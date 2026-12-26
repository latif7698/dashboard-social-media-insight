# Kontrol keamanan dan uji negatif

- Satu origin untuk UI dan API. HTTPS saat deploy. Gunakan pustaka Argon2id untuk sandi, sesi acak server-side dengan cookie HttpOnly, Secure saat HTTPS, SameSite=Lax. Rotasi saat login, kedaluwarsa dan cabut saat logout. Validasi Origin dan token CSRF pada perubahan terautentikasi. Batasi percobaan login dan gunakan pesan generik.
- Setiap query privat harus memfilter pemilik dari sesi. Abaikan klaim owner_id dari klien. Coba akses detail, daftar, impor dan ekspor akun B dari sesi A. Harus 404 tanpa data B. Tanpa sesi harus 401.
- Tolak CSV di atas 5 MiB atau 20.000 baris sebagai batas awal. Batasi panjang teks. SQL berparameter, tampilkan komentar sebagai teks biasa. Jangan menyimpan file asli setelah validasi. Hindari token, email dan teks komentar dalam log.
- Pisahkan akun DB migrasi dan runtime. Rahasia hanya melalui environment atau secret manager. OAuth berikutnya memakai izin baca minimum, state, redirect URI terdaftar dan PKCE bila didukung. Enkripsi token di server, pisahkan kunci, hentikan sinkronisasi saat akses dicabut.
- Sebelum memakai data nyata tetapkan retensi sesuai izin tiap sumber. Uji penghapusan data turunan dan pemulihan cadangan di DB terisolasi. Audit waktu, akun, jenis operasi, hasil serta request_id tanpa payload.
