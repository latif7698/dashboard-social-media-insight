# Urutan pengerjaan

- [ ] T01 — Buat backend FastAPI, dependensi terkunci, PostgreSQL lokal via Compose, Alembic, .env.example, GET /api/v1/health, pytest dan Ruff. Buktikan health 200 dan migrasi awal berjalan pada DB tes. Tanpa UI.
- [ ] T02 — Users, sessions, accounts. Sediakan CLI bootstrap pemilik dan akun simulasi. Uji logout, CSRF, pengguna A terhadap B dan tanpa sesi.
- [ ] T03 — Migrasi data dan impor tiga CSV. Uji impor ulang, batas ukuran dan rollback saat baris invalid.
- [ ] T04 — Overview, daftar dan detail konten. Untuk 2 Desember WIB uji perubahan +250, interaksi 80, ER 10%. Uji baseline hilang, reach nol, koreksi negatif dan metrik kosong.
- [ ] T05 — Audiens dan komentar. Uji tema jadwal berdasar kata utuh “kapan”, satu cocok dari dua. Uji periode audiens tidak cocok menghasilkan daftar kosong.
- [ ] T06 — Ekspor OpenAPI, cocokkan dengan frame Figcraft. Jalankan tes kontrak dan isolasi data sebelum integrasi UI.
- [ ] T07 — Setelah akun uji tersedia, validasi satu konektor resmi baca-saja, catat daftar metrik didukung, kuota, pencabutan dan retensi. Pertahankan jalur CSV.
