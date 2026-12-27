# Arsitektur backend dan skema v2

T01 menyediakan satu proses FastAPI, router health, migrasi Alembic kosong dan PostgreSQL lokal. Skema di bawah adalah rancangan T02–T05. Tambahkan modul auth, accounts, ingestion, analytics, audience dan comments ketika tugasnya dikerjakan. Router memvalidasi masukan Pydantic, mengambil pemilik dari sesi, lalu memanggil operasi domain yang menggunakan SQLAlchemy 2. Satu transaksi mencakup satu operasi tulis. Health dapat berjalan tanpa DB. Konfigurasi per lingkungan dan hak DB dijelaskan dalam [spesifikasi keamanan](security.md).

**DRAFT T03–T05.** Seluruh rincian kontrak data baru pada halaman ini menunggu pemeriksaan sumber dan persetujuan pemilik. Angka fixture adalah simulasi internal. Lihat [daftar keputusan](DECISIONS.md).

## Lingkungan pengembangan T02

**APPROVED.** Deployment awal lokal pada WSL Ubuntu dan Docker, dengan FastAPI, PostgreSQL dan frontend React + Vite pada localhost. Produksi di luar tahap ini.

[Compose](../compose.yaml) mendefinisikan satu layanan DB dengan image `postgres:15-alpine`, volume `pgdata` dan port host yang terikat pada `127.0.0.1` (default 5432). [Contoh environment](../.env.example) menggunakan database `social_monitor` dan pengguna bootstrap `social_migrator`. [README](../README.md) menjalankan Uvicorn dari WSL pada `127.0.0.1:8000`. Alamat bind tersebut menjelaskan sisi server. Origin yang dilihat browser ditentukan oleh URL frontend dan cara browser mengakses API.

[Manifest backend](../backend/pyproject.toml) mencantumkan FastAPI, psycopg, SQLAlchemy dan Alembic. Pilihan argon2-cffi untuk T02 sudah disetujui dan belum tercantum di manifest.

### Komunikasi frontend dan backend lokal

**APPROVED.** Di WSL Ubuntu lokal, buka React/Vite pada `http://localhost:5173` dan gunakan `localhost` secara konsisten di browser. React meminta path relatif seperti `/api/v1/session`. Vite meneruskan permintaan dengan prefix `/api/v1` utuh ke FastAPI pada `http://127.0.0.1:8000`. Backend mengakses PostgreSQL melalui Docker Compose.

**PROPOSED.** Contoh bagian konfigurasi server Vite untuk nilai lokal yang disetujui:

```ts
server: {
  host: "localhost",
  port: 5173,
  strictPort: true,
  proxy: {
    "/api/v1": {
      target: "http://127.0.0.1:8000",
      changeOrigin: false
    }
  }
}
```

Jika port 5173 terpakai, startup Vite harus gagal dengan kesalahan yang terlihat. Berpindah port akan mengubah origin browser. Sebelum T02 ditandai selesai, uji dari lingkungan tempat proses Vite benar-benar berjalan bahwa target loopback dapat dijangkau dan permintaan relatif ke `/api/v1/health` mencapai rute FastAPI dengan prefix utuh. Akses langsung ke FastAPI hanya menguji sisi backend. Uji pula kegagalan startup saat port terpakai dan [alur sesi melalui browser](security.md#browser-origin-dan-csrf).

| Konfigurasi | Hasil pemeriksaan repositori |
|---|---|
| Startup dan bind backend | Perintah Uvicorn di README memakai `main:app` dari `backend/` dengan bind `127.0.0.1:8000`. Aplikasi memasang router health pada prefix `/api/v1`. |
| Environment | `.env.example` mendefinisikan `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, dan `POSTGRES_PORT`. Pengaturan origin frontend dan target proxy belum tercantum. |
| Konfigurasi dan startup frontend | Repositori belum memuat `vite.config.ts`, manifest paket frontend, atau skrip pengembangan frontend. |
| Environment integrasi | **OPEN DECISION.** Nama variabel untuk origin frontend yang diizinkan di backend dan target upstream di Vite masih terbuka. Nilai lokal keduanya sudah disetujui. |

### Inisialisasi PostgreSQL lokal

**APPROVED — opsi B.** Pada implementasi mendatang, Docker Compose akan memasang skrip inisialisasi ke `/docker-entrypoint-initdb.d/`. Skrip dijalankan oleh image PostgreSQL hanya saat direktori data kosong pertama kali diinisialisasi. Restart atau pembuatan ulang container dengan volume yang sudah diinisialisasi akan melewati skrip. Pertahankan volume yang sudah ada. Penyesuaian role pada volume tersebut memerlukan instruksi implementasi terpisah.

Role bootstrap menyiapkan role dan kepemilikan awal. Alembic memakai role migrator melalui `MIGRATION_DATABASE_URL`. Aplikasi memakai role runtime melalui `DATABASE_URL`. Ketiganya memakai identitas dan kredensial terpisah. [Hak akses dan rencana uji](security.md#role-postgresql-lokal)

## Model relasional yang direncanakan

ID internal adalah UUID, timestamp memakai timestamptz. Kolom wajib kecuali bertanda nullable. Kunci alami sumber selalu dinilai di dalam satu akun. FK ke induk membatasi penghapusan selama baris anak masih ada. Rencana penghapusan data nyata memerlukan kebijakan retensi.

| Tabel | Kolom dan batas integritas | Indeks akses selain PK/UNIQUE |
|---|---|---|
| users | id PK, email unik setelah trim dan normalisasi huruf kecil, password_hash berisi hash Argon2id terenkode | Unik email juga untuk login |
| sessions | token_hash PK, user_id FK users, created_at, expires_at, revoked_at nullable. csrf_token acak per sesi, dapat dibaca kembali untuk sesi valid | user_id, expires_at |
| Percobaan login (PROPOSED, bentuk tabel T02) | ID reservasi, kunci IP dan pasangan berpseudonim, status reservasi/gagal, waktu reservasi, waktu kegagalan bila ada, expiry sesuai status. Siklus hidup mengikuti [desain limiter](security.md#pembatas-login-di-postgresql) | (kunci IP, expiry), (kunci pasangan, expiry), expiry untuk cleanup |
| accounts | id PK, owner_id FK users, platform, external_id, label, last_sync_at nullable, source_status. UNIQUE(owner_id, platform, external_id) | (owner_id,id) untuk daftar |
| imports | id PK, account_id FK accounts, kind, digest SHA-256 berkas, status, imported_at, inserted, skipped. UNIQUE(account_id,id) dan UNIQUE(account_id,kind,digest) untuk status succeeded | (account_id,imported_at) |
| contents | id PK, account_id FK accounts, external_id, title, published_at, import_id. UNIQUE(account_id,external_id) dan UNIQUE(account_id,id) | FK impor |
| snapshots | account_id, content_id, captured_at, import_id, views, reach, likes, comments_count, shares, saves. PK(content_id,captured_at). Enam metrik bigint nullable, masing-masing ≥0 | FK impor, (account_id,captured_at) |
| comments | id PK, account_id, external_id, content_id, created_at, body, topics berupa array teks, import_id. UNIQUE(account_id,external_id) | (account_id,created_at,id), (account_id,content_id), FK impor |
| audience | account_id FK accounts, population, period_start, period_end, dimension, bucket, unit, value numeric, import_id. PK(account_id,population,period_start,period_end,dimension,bucket,unit). period_end > period_start | FK impor |

Untuk setiap tabel hasil impor, FK (account_id,import_id) menunjuk imports(account_id,id). Pada snapshots dan comments, FK (account_id,content_id) menunjuk contents(account_id,id). Indeks FK impor menggunakan pasangan kolom dalam urutan itu. Akses anak memeriksa accounts.owner_id beserta ID akun dan objek dalam query yang sama.

last_sync_at adalah waktu commit impor atau sinkronisasi terakhir yang berhasil. Akun baru memakai null dan source_status=pending, sukses menjadi ready. Untuk konektor terverifikasi kelak, error dan revoked mewakili kegagalan sumber dan izin dicabut. Usia data dihitung dari waktu, bukan ditebak dari nilai metrik. File invalid tidak mengubah status sinkronisasi.

## Kontrak CSV simulasi T03

Baca CSV UTF-8 (BOM opsional), delimiter koma, kutip ganda sesuai CSV. Header unik, nama persis, urutan bebas. Tolak header asing, baris dengan jumlah kolom keliru, ID kosong, waktu tanpa offset, karakter NUL, dan teks yang melampaui batas. Akun ditentukan dari URL. Batasi 5 MiB per file selama membaca dan 20.000 baris data, di luar header. File tanpa header atau hanya header menghasilkan 422. Baris kesalahan menghitung record logis mulai 2 untuk data pertama.

| kind dan fixture | Kolom wajib terisi | Kolom opsional dan aturan |
|---|---|---|
| [metrics](fixtures/metrics.csv) | external_id, title, published_at, captured_at. Snapshot pada atau setelah publikasi | views, reach, likes, comments_count, shares, saves boleh hilang dari header atau kosong, menjadi null. Angka bulat desimal nonnegatif dalam rentang bigint. Nol merupakan pengukuran. |
| [comments](fixtures/comments.csv) | external_id, content_external_id, created_at, body. Konten sudah diimpor ke akun tujuan | Tidak ada. topics dihitung server. |
| [audience](fixtures/audience.csv) | population, period_start, period_end, dimension, bucket, value, unit | Semua wajib. Kosakata awal simulasi: followers, dimensi country/region/age/gender, unit percent (desimal 0–100) atau count (bulat nonnegatif). Bucket berupa label agregat sumber, termasuk OTHER. |

Untuk profil CSV internal, batas karakter ID eksternal dan bucket 255, title 500, body 10.000. Waktu RFC3339 dengan offset dinormalisasi ke UTC. Nilai kategori dibaca persis. Nilai numeric harus hingga. Data agregat parsial tidak dipaksa berjumlah 100%. Perluasan kosakata saat sumber tersedia memerlukan kesepakatan kontrak.

Impor metrics membuat konten dan snapshot. Identitas konten dengan metadata berbeda atau kunci snapshot, komentar, atau audiens dengan isi berbeda menghasilkan 409. Referensi konten yang tidak dikenal di akun tujuan menghasilkan 422 tanpa membocorkan akun lain. Baris identik dalam file atau impor sebelumnya dihitung skipped. inserted menghitung baris logis baru, termasuk satu baris metrics yang membuat dua objek. Berkas identik yang pernah sukses menghasilkan inserted=0 dan skipped sebanyak seluruh baris. Jangan menimpa provenance baris lama.

Commit data, catatan imports berstatus succeeded, penghitung dan waktu sinkronisasi secara atomik. Serialisasikan impor per akun dengan lock pada akun lalu cek ulang digest dan kunci alami. Pada kegagalan, rollback seluruh transaksi. Catat kegagalan dalam audit terpisah dengan request_id, kode dan nomor baris bila diketahui. Jangan menyimpan file asli. Untuk konektor mendatang, majukan cursor sesudah commit, hormati Retry-After, batasi retry dan hentikan akses setelah izin dicabut.

## Perhitungan T04 dan T05

Rentang pengukuran [from,to) berlaku pada waktu snapshot. Populasi konten mencakup milik akun yang terbit sebelum to. Baseline adalah snapshot terakhir sebelum from. Akhir adalah snapshot terakhir di dalam rentang. Jika keduanya tersedia dan views terisi, views_delta = akhir − baseline. Selisih negatif tetap disajikan dengan reason=negative_correction. Untuk delta null, prioritas reason ialah missing_snapshot, missing_baseline, lalu missing_views. Jangan membawa snapshot lama sebagai pengukuran dalam rentang.

Overview menjumlahkan delta valid termasuk koreksi. eligible_contents menghitung pasangan valid dan total_contents seluruh populasi. Tanpa pasangan valid, hasil null dengan reason=no_valid_pairs. last_snapshot_at adalah waktu pengukuran akhir terbaru di rentang, nullable. Suka, komentar, bagikan dan simpan pada snapshot akhir membentuk interactions jika semua komponen terisi dan perhitungan diizinkan. engagement_rate_pct = 100 × interactions / reach jika reach > 0. Jika syarat gagal, nilai turunan null. Precision dipertahankan sampai presentasi. Grafik menampilkan nilai kumulatif tiap snapshot.

Komentar disaring menurut created_at. Kamus MVP memetakan kata utuh “kapan” ke jadwal dengan pencocokan Unicode tanpa membedakan kapitalisasi. “Kapankah” tidak cocok. Satu ID hanya dihitung sekali per tema, boleh masuk beberapa tema. Tanpa kecocokan, topics=[]. sample_size menghitung semua komentar setelah filter sebelum paginasi, termasuk yang tidak bertema. Audiens menggunakan kecocokan tepat kedua batas periode, populasi dan dimensi. Lihat [kontrak API dan contoh penerimaan](api.md).

## Pemeriksaan sebelum finalisasi T03–T05

| Aspek | Bukti tersedia dan pemeriksaan yang masih diperlukan |
|---|---|
| Definisi dan sumber | Fixture metrics memberi nilai kumulatif simulasi per konten untuk views, reach, likes, comments_count, shares dan saves. Untuk **setiap** metrik dan platform, catat field asli, definisi resmi, satuan, jenis akun/konten, izin, periode dan tautan dokumentasi berversi atau bertanggal. Ketersediaan dan kesetaraan lintas platform belum terverifikasi. |
| Audiens dan komentar | Fixture audience memakai persentase followers per negara. Fixture comments berisi dua komentar, satu cocok dengan tema jadwal. Verifikasi populasi, penyebut, periode agregasi dan cakupan pengambilan komentar pada ekspor berizin. |
| Struktur dan validasi CSV | Tiga fixture memperlihatkan header dan contoh nilai. Uji profil DRAFT di atas terhadap ekspor berizin, termasuk kolom opsional, encoding, offset waktu, nilai di luar rentang, batas ukuran dan jumlah baris. |
| Nilai hilang dan duplikasi | Uji nol, sel kosong dan kolom metrik absen secara terpisah. Periksa kunci alami per akun, duplikat identik dalam dan antarfile, konflik isi dan rollback. |
| Provenance | Digest dan import_id pada rancangan melacak file asal. Untuk data nyata, sepakati bagaimana asal simulasi/ekspor, platform, akun sumber, waktu pengamatan dan versi pemetaan dapat ditelusuri per baris. |
| Baseline dan periode | Fixture 2 Desember WIB menghasilkan 1000 − 750 = 250 tayangan. Tinjau batas [from,to), pemilihan snapshot, populasi, koreksi negatif serta hasil jika baseline atau snapshot akhir hilang. |
| Engagement rate | Pada fixture, (60 + 10 + 5 + 5) / 800 × 100 = 10%. Ini rasio terhadap reach pada snapshot akhir. Cocokkan komponen, pembagi, cakupan waktu dan izin per platform. Uji reach nol dan komponen hilang sebelum menyepakati rumus. |
| Respons API | Cocokkan tipe, satuan, null, daftar kosong, reason, cakupan, urutan, cursor, filter dan envelope kesalahan per endpoint dengan contoh [respons DRAFT](api.md) dan kebutuhan tampilan. |

Untuk setiap pemetaan, simpan rujukan resmi dan temuan dari ekspor berizin secara terpisah dari hasil fixture dan usulan internal. Tinjau ketidaksesuaian bersama pemilik sebelum finalisasi.
