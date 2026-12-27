# Tugas aktif v2

- [x] T01 — Buat backend FastAPI, dependensi terkunci, PostgreSQL lokal via Compose, Alembic, .env.example, GET /api/v1/health, pytest dan Ruff. Buktikan health 200 dan migrasi awal berjalan pada DB tes. Tanpa UI.
  - Bukti audit: health publik 200 dan revisi `0001_baseline` terbaca pada PostgreSQL Compose khusus tes. Dari `backend/`, audit mencatat `pytest -v` gagal saat koleksi karena impor `main`, sedangkan `python -m pytest -v` lulus kedua tes. [Perintah audit](README.md#pengujian)
- [ ] T02 — Users, sessions, accounts. Sediakan CLI bootstrap pemilik dan akun simulasi. Uji logout, CSRF, pengguna A terhadap B, tanpa sesi, kedaluwarsa 12 jam, rotasi, Origin dan batas login. Desain CSRF, batas login PostgreSQL dan pilihan argon2-cffi disetujui. Vite Development Proxy untuk path relatif `/api/v1/...` disetujui pada development lokal. Implementasi menunggu konfigurasi dan keputusan T02 yang masih terbuka serta instruksi pemilik. Rincian tercatat di [keputusan](docs/DECISIONS.md).
- [ ] T03 — Migrasi data dan impor tiga CSV. Uji impor ulang, batas ukuran dan rollback saat baris invalid.
- [ ] T04 — Overview, daftar dan detail konten. Untuk 2 Desember WIB uji perubahan +250, interaksi 80, ER 10%. Uji baseline hilang, reach nol, koreksi negatif dan metrik kosong.
- [ ] T05 — Audiens dan komentar. Uji tema jadwal berdasar kata utuh “kapan”, satu cocok dari dua. Uji periode audiens tidak cocok menghasilkan daftar kosong.
- [ ] T06 — Ekspor OpenAPI, cocokkan dengan frame Figcraft. Jalankan tes kontrak dan isolasi data sebelum integrasi UI.
- [ ] T07 — Setelah akun uji tersedia, validasi satu konektor resmi baca-saja, catat daftar metrik didukung, kuota, pencabutan dan retensi. Pertahankan jalur CSV.
