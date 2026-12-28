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
| APPROVED | Anggaran RAM awal lokal T02 **512 MiB untuk total backend**: FastAPI/Uvicorn, supervisor/reloader, seluruh worker/anak backend, SQLAlchemy/koneksi klien, aplikasi dan verifikasi Argon2. Server PostgreSQL, React/Vite, overhead WSL/Docker di luar anggaran. Hanya perencanaan/evaluasi development, bukan produksi atau izin implementasi. Tugas saat ini dokumentasi; eksekusi memerlukan instruksi tersendiri. [Rencana dan batas bukti](t02-memory-budget.md) |
| APPROVED FOR TEST PLANNING | Kandidat untuk total backend 512 MiB: reserve 128 MiB, early-stop RSS agregat 384 MiB, minimum headroom host 256 MiB, stop saat aktivitas swap meningkat, sampling RSS 100 ms, sampling PSI 1 detik, idle 30 detik sebelum/sesudah. Belum dikalibrasi terhadap baseline FastAPI, bukan parameter keamanan final atau izin eksekusi. [Kandidat dan dasar](t02-memory-budget.md#kandidat-kebijakan-untuk-perencanaan-pengujian) |
| PROPOSED | Pemicu memory PSI `full` meningkat dalam satu jendela 1 detik dan `some` meningkat dalam dua jendela 1 detik berturut-turut perlu validasi false positive. PSI global WSL tidak mengisolasi backend; catat/tinjau, jangan langsung mengatribusikan kekurangan RAM backend. E1 tidak membuktikan margin atau konkurensi aman. |
| OPEN DECISION | Docker Engine native di WSL Ubuntu dikonfirmasi pemilik. Rencana B1 (PROPOSED, design only) tersedia di [dokumen anggaran](t02-memory-budget.md#b1--rencana-implementasi-baseline-memori-t01-design-only-belum-dijalankan): 3 run, 10 request health serial, tanpa PostgreSQL karena health tidak memakai DB. Masih terbuka: izin membuat `benchmarks/backend_memory/collect.py`, izin menjalankan B1 (NOT AUTHORIZED), konfirmasi tanpa PostgreSQL, parameter OPEN pada rencana, serta konfigurasi worker/reloader aktual. Pool, target latensi dan konkurensi T02 belum ditetapkan. [Rencana baseline T01](t02-memory-budget.md#rencana-baseline-backend-yang-tersedia-saat-ini-t01-belum-dijalankan) |
| BLOCKED | Parameter hashing final menunggu target latensi, asumsi konkurensi, kalibrasi kandidat anggaran dan pengukuran backend pada mesin target. Benchmark E1 mandiri maupun baseline T01 health-only bukan pengukuran kapasitas login T02. |
| APPROVED | Pada development lokal, frontend di `http://localhost:5173` memakai path relatif `/api/v1/...` melalui Vite Development Proxy ke FastAPI di `http://127.0.0.1:8000`. Cookie sesi HttpOnly, token CSRF per sesi, dan validasi Origin tetap berlaku. Jalur ini tidak membutuhkan CORS. |
| PROPOSED | Contoh konfigurasi Vite memakai `strictPort: true` dan `changeOrigin: false`. Uji proxy dan sesi di browser diperlukan sebelum T02 selesai. [Rancangan dan kriteria uji](backend.md#komunikasi-frontend-dan-backend-lokal) |
| OPEN DECISION | Nama variabel environment dan perintah startup frontend masih terbuka. Konfigurasi produksi ditunda hingga produksi masuk cakupan. [Inventaris konfigurasi](backend.md#komunikasi-frontend-dan-backend-lokal) |
| APPROVED | Opsi B untuk development lokal. Skrip init Docker Compose menyiapkan role bootstrap, migrator dan runtime terpisah pada inisialisasi pertama direktori data. Volume lama dipertahankan. Kredensial dipasok melalui environment privat atau secrets tanpa password hardcoded. Uji hak minimum runtime pada DB tes menunggu instruksi implementasi. [Spesifikasi inisialisasi](backend.md#inisialisasi-postgresql-lokal) |
| OPEN DECISION | Apa nama ketiga role lokal, mekanisme kredensial yang dipilih (environment privat atau secrets), dan operasi DML yang diizinkan per tabel T02 untuk runtime? |
| BLOCKED | Implementasi T02 menunggu penyelesaian spesifikasi serta instruksi tersendiri dari pemilik. |

## Keputusan terbuka di luar T02

- PROPOSED — DRAFT T03–T05 memerlukan tinjauan per sumber dan persetujuan kontrak. Sumber resmi, jenis akun dan contoh ekspor berizin mana yang akan dipakai untuk mencocokkan fixture dengan data nyata? [Pemeriksaan sebelum finalisasi](backend.md#pemeriksaan-sebelum-finalisasi-t03t05)
- BLOCKED — Sebelum T07, tetapkan izin, kelayakan metrik, retensi log/data serta prosedur pencabutan.
