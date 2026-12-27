# Keputusan teknis v2

APPROVED menandai persyaratan atau desain yang disetujui. PROPOSED menandai rekomendasi yang menunggu persetujuan. OPEN DECISION memerlukan keputusan pemilik. BLOCKED menandai pekerjaan yang belum dapat dilanjutkan. Persetujuan desain T02 hanya berlaku untuk spesifikasi. Implementasi mengikuti [urutan tugas](../TASKS.md). Detail baru berstatus usulan sampai pemilik menyetujuinya.

| Status | Keputusan dan konsekuensi |
|---|---|
| APPROVED | Satu backend modular, PostgreSQL, SQLAlchemy 2 dan Alembic. Health adalah liveness publik. Baseline T01 hanya mencatat revisi. |
| APPROVED | T02 memakai sesi server-side, Argon2id melalui argon2-cffi, kedaluwarsa absolut 12 jam, cookie HttpOnly, SameSite=Lax dan Secure di produksi. Mutasi memakai Origin dan perlindungan CSRF. Pemilik berasal dari sesi. Pisahkan role runtime dan migrasi. |
| APPROVED | Tiga CSV simulasi atau ekspor berizin, transaksi per file, konflik ditolak, nilai hilang null, koreksi negatif dipertahankan, tema deterministik. Konektor adalah kandidat sampai T07. |
| APPROVED | Token CSRF acak per sesi tersimpan di server. Pemegang sesi valid dapat mengambilnya kembali melalui GET /api/v1/session. Semua respons autentikasi dan sesi memakai `Cache-Control: no-store`. |
| APPROVED | Limiter bersama di PostgreSQL tanpa Redis. Batas awal yang dapat dikonfigurasi adalah 5 kegagalan per pasangan akun/IP dan 50 per IP dalam 15 menit. |
| APPROVED | Pemilik memasang argon2-cffi secara manual untuk hashing dan verifikasi Argon2id. Perubahan manifest dan lock menunggu instruksi tersendiri. |
| PROPOSED | **DRAFT T03–T05.** Seluruh rincian baru pada [kontrak API](api.md) dan [aturan data](backend.md), termasuk pemetaan metrik, profil CSV, baseline, field respons dan status sumber, menunggu tinjauan pemilik. |
| APPROVED | PostgreSQL mereservasi kapasitas kedua kuota secara atomik sebelum verifikasi. Reservasi memiliki batas waktu. Sukses boleh melepaskan slotnya sendiri. Kegagalan tetap berlaku dalam jendela bergulir. Cleanup oportunistik boleh dilakukan pada MVP. |
| APPROVED | Argon2id memakai `RFC_9106_LOW_MEMORY` sebagai kandidat awal benchmark saja. |
| APPROVED | Deployment awal hanya lokal pada WSL Ubuntu dan Docker. PostgreSQL berjalan melalui Docker, API menggunakan FastAPI dan frontend menggunakan React + Vite pada localhost. Produksi di luar tahap ini. |
| APPROVED | Origin pengembangan mengikuti frontend aktual. Forwarded headers hanya dapat dipakai dari proxy yang dikonfigurasi eksplisit. Role migrator dan runtime terpisah. |
| PROPOSED | Gunakan satu catatan per percobaan dan transaksi singkat per IP. Pemilik perlu meninjau alur finalisasi dan penanganan hasil yang terlambat. [Rancangan transaksi](security.md#pembatas-login-di-postgresql) |
| BLOCKED | Durasi reservasi dan respons API saat verifikasi selesai setelah expiry menunggu keputusan. |
| BLOCKED | Parameter hashing final menunggu target latensi, anggaran RAM, asumsi konkurensi dan hasil benchmark pada mesin target. |
| APPROVED | Pada development lokal, frontend di `http://localhost:5173` memakai path relatif `/api/v1/...` melalui Vite Development Proxy ke FastAPI di `http://127.0.0.1:8000`. Cookie sesi HttpOnly, token CSRF per sesi, dan validasi Origin tetap berlaku. Jalur ini tidak membutuhkan CORS. |
| PROPOSED | Contoh konfigurasi Vite memakai `strictPort: true` dan `changeOrigin: false`. Uji proxy dan sesi di browser diperlukan sebelum T02 selesai. [Rancangan dan kriteria uji](backend.md#komunikasi-frontend-dan-backend-lokal) |
| OPEN DECISION | Nama variabel environment dan perintah startup frontend masih terbuka. Konfigurasi produksi ditunda hingga produksi masuk cakupan. [Inventaris konfigurasi](backend.md#komunikasi-frontend-dan-backend-lokal) |
| APPROVED | Opsi B untuk development lokal. Skrip init Docker Compose menyiapkan role bootstrap, migrator dan runtime terpisah pada inisialisasi pertama direktori data. Volume lama dipertahankan. Kredensial dipasok melalui environment privat atau secrets tanpa password hardcoded. Uji hak minimum runtime pada DB tes menunggu instruksi implementasi. [Spesifikasi inisialisasi](backend.md#inisialisasi-postgresql-lokal) |
| OPEN DECISION | Apa nama ketiga role lokal, mekanisme kredensial yang dipilih (environment privat atau secrets), dan operasi DML yang diizinkan per tabel T02 untuk runtime? |
| BLOCKED | Implementasi T02 menunggu penyelesaian spesifikasi serta instruksi tersendiri dari pemilik. |

## Keputusan terbuka di luar T02

- PROPOSED — DRAFT T03–T05 memerlukan tinjauan per sumber dan persetujuan kontrak. Sumber resmi, jenis akun dan contoh ekspor berizin mana yang akan dipakai untuk mencocokkan fixture dengan data nyata? [Pemeriksaan sebelum finalisasi](backend.md#pemeriksaan-sebelum-finalisasi-t03t05)
- BLOCKED — Sebelum T07, tetapkan izin, kelayakan metrik, retensi log/data serta prosedur pencabutan.
