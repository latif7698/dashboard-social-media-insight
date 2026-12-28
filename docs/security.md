# Spesifikasi keamanan v2

T01 hanya membuka health publik. Kontrol berikut menjadi kriteria implementasi T02 dan tugas data berikutnya. Status usulan dicatat di [keputusan proyek](DECISIONS.md).

## Login dan sesi

CLI bootstrap membuat pemilik menggunakan sandi yang dimasukkan tanpa echo. Gunakan PasswordHasher dari argon2-cffi dengan Argon2id, salt otomatis dan parameter terenkode dalam hash. Verifikasi melalui verify. Untuk email tak dikenal, lakukan verifikasi terhadap dummy hash dengan biaya setara. Beri 401 generik untuk identitas atau sandi salah. Setelah verifikasi berhasil, gunakan check_needs_rehash dan simpan hash baru bila perlu. Kalibrasikan biaya memori dan waktu pada mesin target sebelum deploy. [Panduan argon2-cffi](https://argon2-cffi.readthedocs.io/en/stable/howto.html)

Simpan hanya hash sandi Argon2id terenkode. Penyimpanan plaintext dan hashing sandi langsung dengan SHA-256 dilarang. **APPROVED** untuk benchmark awal saja. Profil Argon2id `RFC_9106_LOW_MEMORY` memakai memory cost 65.536 KiB (64 MiB per operasi), time cost 3 iterasi, parallelism 4 lane, salt 16 byte dan hash 32 byte. Instalasi manual oleh pemilik. [RFC 9106 §4](https://www.rfc-editor.org/rfc/rfc9106.html#section-4), [profil argon2-cffi](https://argon2-cffi.readthedocs.io/en/stable/parameters.html)

**BLOCKED** untuk parameter final. Target latensi login dan jumlah verifikasi simultan belum ditentukan. Anggaran awal 512 MiB disetujui untuk total backend lokal (seluruh worker/supervisor/reloader, SQLAlchemy/aplikasi dan Argon2), tidak termasuk PostgreSQL, React/Vite, overhead WSL/Docker. Kandidat reserve 128 MiB, early-stop RSS agregat 384 MiB, headroom host 256 MiB, stop saat swap meningkat, sampling RSS 100 ms/PSI 1 detik dan idle 30 detik sebelum/sesudah berstatus APPROVED FOR TEST PLANNING saja, belum dikalibrasi atau diizinkan untuk dieksekusi. Pemicu PSI tetap PROPOSED; RSS backend aktual belum diukur. [Rencana anggaran memori](t02-memory-budget.md) Jika ada N verifikasi aktif di seluruh worker pada satu host, estimasi memori kerja profil kandidat adalah N × 64 MiB, ditambah memori dasar worker dan overhead runtime. Empat lane sudah tercakup dalam 64 MiB. Batas kegagalan per IP tidak menetapkan nilai N.

**PROPOSED** untuk pengukuran. Setelah target dikonfirmasi, catat versi pustaka, CPU, batas RAM dan jumlah worker. Ukur memori puncak, latensi verifikasi dan latensi login termasuk antrean pada satu login dan pada konkurensi target. Bandingkan dengan anggaran sebelum mengusulkan parameter final. Hasil ukur backend/login belum tersedia; [E1 mandiri](../benchmarks/argon2/REPORT.md#e1--verifikasi-pada-tiga-proses-baru-tanpa-hashing-lokal) hanya mengukur proses benchmark, bukan kapasitas backend.

Buat token sesi opak dari 32 byte acak sistem dan simpan hanya digest SHA-256 sebagai kunci pencarian. Saat login sukses, cabut sesi lama dari cookie yang disampaikan dan terbitkan token baru dalam satu transaksi. Kedaluwarsa absolut pada created_at + 12 jam, tanpa perpanjangan oleh aktivitas. Setiap permintaan memeriksa revoked_at dan expires_at terhadap waktu server. Logout mencabut sesi di DB sebelum mengosongkan cookie dengan atribut path yang sama. Token lama, kedaluwarsa dan dicabut menghasilkan 401.

## Pembatas login di PostgreSQL

Batas awal yang disetujui adalah 5 kegagalan per pasangan akun/IP dan 50 kegagalan per IP dalam 15 menit. Kedua ambang dan durasi jendela harus dapat diatur per lingkungan. Setelah salah satu batas tercapai, tolak percobaan berikutnya dengan 429 dan `Retry-After` dalam detik hingga kedua batas mengizinkan percobaan. Pada jaringan kampus atau NAT, satu IP dapat mewakili banyak pengguna. Pantau frekuensi 429 per jenis batas dan uji beban login bersama sebelum mengusulkan perubahan ambang. Gunakan alamat peer koneksi. Abaikan Forwarded dan X-Forwarded-* kecuali peer adalah proxy tepercaya yang dikonfigurasi eksplisit dan rantai penerusan telah ditetapkan.

**APPROVED.** Setiap reservasi aktif memakai satu slot di kedua kuota. Reservasi kedaluwarsa memulihkan kapasitas meski worker berhenti. Login sukses hanya boleh melepaskan slot percobaannya sendiri. Kegagalan memakai jendela bergulir 15 menit. Entri kedaluwarsa langsung diabaikan. Penghapusan fisik boleh menunggu trafik berikutnya.

**PROPOSED.** Rancangan transaksi untuk ditinjau sebelum implementasi:

1. Setelah validasi Origin dan input, gunakan email ternormalisasi dan IP efektif. Dalam transaksi PostgreSQL, ambil lock eksklusif per IP yang sama bagi seluruh worker (termasuk saat IP pertama kali terlihat), lalu baca keadaan terkini dan waktu DB setelah memperoleh lock. Untuk masing-masing kuota, hitung reservasi aktif ditambah kegagalan yang masih dalam jendela. Jika salah satu penuh, kembalikan 429 tanpa menulis percobaan. Jika keduanya tersedia, simpan satu reservasi ber-ID unik dengan waktu expiry lalu commit. Jalankan verifikasi di luar transaksi.
   Dengan satu slot tersisa, hanya transaksi pertama yang memperoleh slot. Transaksi berikutnya membaca hasil commit setelah memperoleh lock, termasuk jika dua identitas berbeda memakai IP yang sama.
2. Saat verifikasi selesai, ambil lock IP yang sama dan periksa ulang ID, status dan expiry dengan waktu DB. Jika sandi salah atau akun tidak dikenal, ubah reservasi aktif menjadi satu kegagalan yang berlaku 15 menit sejak hasil dicatat. Perubahan status menggantikan slot yang sama di kedua hitungan. Commit sebelum mengirim 401 generik.
3. Jika sandi benar, lepaskan reservasi aktif itu dan rotasi sesi dalam satu transaksi. Kirim cookie hanya sesudah commit. Rollback mempertahankan keadaan sebelum transaksi. Finalisasi ulang atau hasil yang tiba pada atau sesudah expiry tidak boleh menambah kegagalan atau menerbitkan sesi.
4. Saat trafik login, hapus entri kedaluwarsa dalam batch terbatas berdasarkan indeks expiry. Pembacaan kuota selalu memfilter expiry, termasuk ketika cleanup tertunda.

**BLOCKED.** Durasi reservasi perlu mencakup verifikasi dan finalisasi pada beban target. Tentukan durasinya setelah benchmark. Untuk hasil yang terlambat, usulan respons adalah 503 sementara tanpa cookie agar klien dapat memulai percobaan baru. Kode ini menunggu persetujuan pemilik.

### Ancaman dan batas perlindungan

| Skenario | Dampak dan respons desain |
|---|---|
| Percobaan terdistribusi terhadap satu akun | Batas pasangan dan IP hanya menggabungkan trafik dari IP yang sama. Volume lintas IP masih dapat membebani verifikasi atau berujung pada pengambilalihan akun. **PROPOSED** untuk meninjau pola kegagalan agregat per identitas berpseudonim dan beban verifikasi sebelum menentukan kontrol tambahan. |
| Penyalahgunaan akun | Kredensial valid dapat menghasilkan login sukses pada percobaan pertama. Limiter berfokus pada kegagalan. Isolasi akses per pemilik dan pencabutan sesi membatasi dampak, tetapi aktivitas dalam akun korban tetap berisiko. |
| Penggunaan IP bersama | Kegagalan satu kelompok dapat menahan login pengguna kampus lain di balik NAT. Pertahankan histori IP saat ada login sukses. Uji dampak 429 pada trafik bersama sebelum mengubah ambang. |

Rujukan untuk ancaman login otomatis dan dampak penguncian akun tersedia di [panduan autentikasi OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html#protect-against-automated-attacks).

## Browser, Origin dan CSRF

**APPROVED.** Browser pada `http://localhost:5173` meminta `/api/v1/...` dari origin yang sama. Proxy harus meneruskan path, metode, `Origin` asli browser, `Cookie` dan `X-CSRF-Token` ke FastAPI serta mengembalikan `Set-Cookie` saat login dan logout. Jalur ini tidak membutuhkan CORS lintas origin. Rute privat tetap memerlukan autentikasi dan mutasi bersesi tetap memerlukan CSRF.

Browser menyimpan cookie sesi host-only untuk host halaman Vite. HttpOnly mencegah JavaScript membaca cookie. Browser tetap menyertakannya pada permintaan yang sesuai. Layanan lain pada host yang sama dapat menerima cookie meski memakai port lain. [RFC 6265 §8.5](https://www.rfc-editor.org/rfc/rfc6265#section-8.5)

Pemilihan Vite sebagai proxy tidak otomatis memberi kepercayaan pada `Forwarded` atau `X-Forwarded-*`. Konfigurasi server ASGI dan aplikasi harus mengabaikannya kecuali peer dan rantai penerusan telah diverifikasi serta dikonfigurasi eksplisit. Saat memakai alamat peer, limiter dapat menghitung beberapa klien sebagai satu IP proxy.

Pada login, logout dan unggahan, FastAPI mencocokkan skema, host dan port header Origin yang diterimanya dengan origin lokal yang disetujui, `http://localhost:5173`. Origin hilang, null atau asing menghasilkan 403 sebelum mutasi. Jangan menyimpulkan Origin dari Host upstream atau forwarded headers. Login memerlukan Origin sebelum sesi tersedia.

Desain CSRF yang disetujui: hasilkan token CSRF independen dari 32 byte acak sistem per sesi baru, simpan nilainya pada baris sesi agar dapat diambil kembali, kirim dalam JSON login dan GET /api/v1/session yang memerlukan sesi. Semua respons autentikasi dan sesi, termasuk respons gagal, memakai `Cache-Control: no-store`. UI menahan token di memori dan mengambil ulang setelah reload. Bandingkan header dengan nilai sesi aktif secara constant-time sebelum perubahan. Token kosong, berbeda atau milik sesi lain mendapat 403. Token lama berhenti berlaku saat sesi dirotasi atau dicabut. Jangan taruh token di URL, cookie CSRF atau log. [Panduan CSRF OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

| Pengaturan | Pengembangan | Produksi |
|---|---|---|
| Transport dan origin | APPROVED untuk origin browser `http://localhost:5173` | Di luar tahap lokal. OPEN DECISION untuk nilai origin produksi. HTTPS wajib, origin publik eksplisit, gagal startup bila hilang atau tidak aman |
| Cookie sesi host-only | HttpOnly, SameSite=Lax, Path=/, Max-Age=43200. Secure boleh mati hanya pada loopback HTTP | Secure, HttpOnly, SameSite=Lax, Path=/, Max-Age=43200, tanpa Domain |
| Database dan rahasia | Compose loopback, .env privat. T01 menggunakan MIGRATION_DATABASE_URL untuk Alembic dan TEST_DATABASE_URL untuk pytest | Pisahkan kredensial migrasi dari DATABASE_URL runtime. Injeksi melalui environment/secret manager, tanpa fallback ke migrator |

Sebelum T02 selesai, uji login, pemulihan token setelah reload, dan logout melalui origin Vite. Periksa Origin yang benar-benar diterima FastAPI saat mutasi, termasuk penolakan Origin asing dan token CSRF salah. Contoh `changeOrigin: false` belum membuktikan perilaku header saat runtime. Periksa atribut cookie di browser, termasuk Path dan SameSite pada penerbitan serta Path yang sama saat penghapusan.

## Otorisasi, audit dan operasi

Pemilik berasal dari sesi. Setiap query privat memfilter owner_id, account_id dan ID anak bila ada. Daftar akun tanpa milik menghasilkan daftar kosong. ID valid milik orang lain dan ID yang tidak ditemukan menghasilkan 404 yang sama. Terapkan pada pembacaan, unggahan, agregat dan cursor. Uji A terhadap B, cookie tidak ada, sesi dicabut dan waktu tepat kedaluwarsa. Uji Origin asing dan hilang, token sesi lain, percobaan login paralel serta pemulihan setelah jendela limiter.

Gunakan parameter SQL, batas CSV dan rollback sesuai [spesifikasi backend](backend.md). Perlakukan komentar sebagai teks. Terbitkan request_id dari server dan kembalikan kesalahan sesuai [kontrak REST](api.md). Audit terstruktur merekam waktu UTC, request_id, operasi, hasil, kode, ID pelaku/akun internal bila diketahui dan nomor baris jika relevan. Catat login, pembatasan, penolakan akses, logout, pencabutan dan hasil impor. Batasi akses log. Hindari sandi, cookie, token, DSN, email, IP mentah, isi CSV dan komentar.

Sebelum data nyata, tetapkan retensi per sumber, uji penghapusan turunan dan pemulihan cadangan di DB terisolasi. OAuth kelak memerlukan scope baca minimum, state, redirect URI terdaftar dan PKCE bila didukung. Simpan token terenkripsi dengan kunci terpisah dan hentikan sinkronisasi ketika izin dicabut.

## Role PostgreSQL lokal

**APPROVED.** Bootstrap hanya untuk inisialisasi. Migrator memiliki skema aplikasi dan objek hasil migrasi. Runtime hanya memperoleh CONNECT pada database, USAGE pada skema aplikasi dan DML yang diperlukan per tabel. Hak efektif runtime, termasuk dari PUBLIC atau keanggotaan role, harus mencegah pembuatan skema dan perubahan struktur objek aplikasi. Runtime tidak memiliki skema atau tabel, hak administratif, maupun akses ke role yang lebih tinggi.

Pasok kredensial melalui variabel lingkungan privat atau secrets. Batasi akses tiap proses pada kredensial yang diperlukannya. Jangan menulis password di skrip, Compose, contoh konfigurasi, repositori atau log.

**Rencana uji setelah instruksi implementasi.** Gunakan volume baru khusus tes. Setelah inisialisasi, jalankan migrasi sebagai migrator untuk membuat objek uji. Buka koneksi baru sebagai runtime, periksa `current_user`, lalu buktikan operasi aplikasi yang diizinkan berhasil. Dalam transaksi uji terpisah, pastikan PostgreSQL menolak `CREATE SCHEMA`, `ALTER SCHEMA` pada skema aplikasi, serta `CREATE TABLE` dan `ALTER TABLE` di skema itu dengan SQLSTATE `42501` (insufficient_privilege). Gunakan nama baru untuk objek yang akan dibuat dan objek milik migrator yang sudah ada untuk percobaan ALTER.
