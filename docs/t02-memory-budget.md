# Perencanaan anggaran memori lokal T02

## Status dan cakupan

**APPROVED — 2026-12-28.** Anggaran awal backend lokal **512 MiB** disetujui untuk perencanaan dan pengujian awal saja, bukan produksi atau persetujuan implementasi T02. Tugas ini hanya menyusun dokumen; tidak menjalankan pengukuran, layanan, E2, atau pengujian konkurensi. [Keputusan proyek](DECISIONS.md)

**APPROVED — cakupan dikonfirmasi pemilik.** Anggaran 512 MiB berlaku untuk **total backend**, termasuk FastAPI/Uvicorn, supervisor/reloader bila digunakan, seluruh worker dan proses anak backend, SQLAlchemy/koneksi klien, objek aplikasi, serta verifikasi Argon2. Bukan 512 MiB per worker. Server PostgreSQL, React/Vite, dan overhead WSL/Docker **di luar** anggaran ini, tetapi tetap memerlukan sumber daya dan headroom host tersendiri. Ini bukan batas seluruh WSL. Persetujuan hanya untuk perencanaan/evaluasi development, bukan produksi, implementasi, atau izin menjalankan uji sekarang. Tidak ada limit OS/container yang dipasang. **PROPOSED:** alat ukur eksternal dicatat terpisah; instrumentasi di dalam proses tetap tercakup RSS backend.

## Bukti tersedia versus kebutuhan yang belum diketahui

**VERIFIED — merujuk hasil terdokumentasi, bukan pengukuran baru.** [Laporan E1](../benchmarks/argon2/REPORT.md#e1--verifikasi-pada-tiga-proses-baru-tanpa-hashing-lokal) mencatat tiga worker benchmark baru yang berjalan berurutan, masing-masing lima verifikasi sukses, tanpa hashing lokal dalam worker. Profil kandidat `RFC_9106_LOW_MEMORY`: memory cost 65536 KiB = 64 MiB, time cost 3, parallelism 4 lane. Empat lane sudah tercakup dalam 64 MiB, bukan empat kali alokasi tersebut.

| Data E1 | Seri 1 | Seri 2 | Seri 3 |
|---|---:|---:|---:|
| Baseline VmRSS worker (KiB) | 22528 | 22656 | 22272 |
| Peak akhir worker (KiB) | 88264 | 88576 | 88212 |

Peak sekitar 86 MiB tersebut **inklusif** Python, pustaka, Argon2, dan overhead benchmark. Jangan menambahkan 64 MiB lagi ke peak ini. Benchmark bukan proses FastAPI/SQLAlchemy dan bukan baseline backend. MemAvailable WSL pada E1 bukan alokasi yang dijamin bagi aplikasi. Guard E1 131072 KiB bukan keputusan reserve backend. Audit E1 juga mencatat guard eskalasi tekanan memori belum lengkap; desain uji berikutnya tidak boleh menganggap keselamatan otomatis telah terbukti.

**UNKNOWN.** RSS backend aktual, biaya pool/koneksi klien, overhead aplikasi T02, peak login/rehash, retensi allocator, kebutuhan PostgreSQL, headroom host saat layanan berjalan bersama, dan kapasitas login simultan belum diukur. Sampel E1 tidak menetapkan p95/p99 login ujung ke ujung.

## ESTIMATED — model estimasi parametrik, bukan hasil ukur

Belum ada dasar untuk angka alokasi per komponen. Model berikut mengidentifikasi besaran yang perlu diukur; tidak menyatakan backend pasti muat dalam 512 MiB.

| Komponen | Isi dan status |
|---|---|
| `B_api` | Baseline Python, FastAPI/Uvicorn, impor, pustaka dan kelompok proses yang disepakati; **UNKNOWN**. |
| `B_dbclient` | Tambahan SQLAlchemy, driver, pool/koneksi dan buffer hasil di sisi klien; **UNKNOWN**. Memori server PostgreSQL dicatat terpisah sesuai cakupan yang disetujui. |
| `B_app` | Tambahan objek permintaan/sesi, antrean, logging dan state aplikasi di luar baseline; **UNKNOWN**. |
| `M_argon` | Memory cost kandidat untuk **satu operasi aktif**: 64 MiB; parameter diketahui, bukan pengukuran total RSS operasi. |
| `O_argon` | Tambahan overhead native/thread/allocator yang belum tercakup komponen lain; **UNKNOWN**. |
| `R` | Kandidat reserve **128 MiB**, **APPROVED FOR TEST PLANNING**, belum dikalibrasi terhadap baseline FastAPI. |

**PROPOSED — skenario awal satu operasi aktif, bukan batas implementasi:**

`B_api + B_dbclient + B_app + 64 MiB + O_argon + R ≤ 512 MiB`.

Secara aritmetika tersisa **448 MiB** untuk semua komponen selain memory cost kandidat. Itu batas ruang perencanaan, **bukan RAM bebas terukur atau bukti kecukupan**. Komponen harus saling eksklusif: jika baseline terukur sudah mencakup SQLAlchemy/driver/pool, jangan menambahkan bagian tersebut lagi. Untuk evaluasi peak backend inklusif, gunakan langsung `peak_backend + R ≤ 512 MiB`, tanpa menambah baseline atau 64 MiB lagi.

Tidak menghitung kapasitas login dari `512 / 64`. Konkurensi permintaan, worker, thread internal Argon2, antrean, dan operasi hashing aktif adalah besaran berbeda. Rehash setelah verifikasi serta dummy verify juga perlu tercakup dalam rancangan beban.

## Kandidat kebijakan untuk perencanaan pengujian

**APPROVED FOR TEST PLANNING:** total backend 512 MiB; kandidat reserve 128 MiB, early-stop RSS agregat 384 MiB, minimum headroom host 256 MiB, stop saat aktivitas swap meningkat, sampling RSS 100 ms, sampling PSI 1 detik, dan idle 30 detik sebelum/sesudah. Persetujuan ini **bukan izin eksekusi**, bukan parameter keamanan final, dan belum dikalibrasi terhadap baseline FastAPI. Detail metode selain yang disebutkan tetap usulan. E1 hanya konteks benchmark serial; ukuran sampelnya tidak membenarkan margin keselamatan secara statistik atau konkurensi aman. Ambang pemicu PSI `full`/`some` di bawah tetap **PROPOSED**, belum disetujui.

| Kebijakan | Usulan numerik dan tindakan | Dasar serta keterbatasan |
|---|---|---|
| Reserve backend `R` — APPROVED FOR TEST PLANNING | **128 MiB (25% dari 512 MiB)**. | Heuristik kebijakan untuk variasi baseline, allocator, startup/reloader dan beban yang belum terukur. Bukan hasil estimasi E1 dan bukan jaminan lonjakan tertampung. Kesamaan angka dengan guard E1 128 MiB tidak menyamakan reserve backend dan headroom host. |
| Batas observasi kelompok backend — APPROVED FOR TEST PLANNING | **384 MiB = 512 − 128 MiB**. Hentikan/tidak mulai fase beban bila jumlah RSS kelompok teramati **≥384 MiB**. | Mempertahankan kandidat reserve yang disetujui untuk rencana uji. Metrik inklusif, tidak ditambah 64 MiB Argon2 atau baseline lagi. Peak E1 sekitar 86 MiB bukan prediksi peak backend. Sampling bukan hard limit OS, sehingga overshoot tetap mungkin. |
| Minimum headroom host efektif — APPROVED FOR TEST PLANNING | **256 MiB**; jangan mulai/hentikan bila headroom efektif **≤256 MiB**. | Usulan dua kali guard E1 128 MiB sebagai kehati-hatian tambahan, bukan hasil kalibrasi. E1 mencatat MemAvailable 2658728–2812884 KiB (sekitar 2,5–2,7 GiB), jauh dari guard; tidak memvalidasi perilaku dekat ambang 256 MiB. |
| Memory PSI `full` — PROPOSED | Hentikan pada **delta `total` >0 mikrodetik** dalam satu jendela observasi **1 detik**. | E1 melaporkan nol, bukan bukti ambang aman. Usulan sensitif terhadap stall menyeluruh; boleh menghentikan karena beban lain di host. |
| Memory PSI `some` — PROPOSED | Hentikan jika **delta `total` >0** pada **2 jendela berurutan**, masing-masing **1 detik**. | Pilihan kebijakan untuk tekanan yang berlanjut, bukan ambang yang diturunkan dari E1. Stall satu jendela tetap dicatat, tidak otomatis dinyatakan aman. |
| Sampling dan observasi — APPROVED FOR TEST PLANNING sebagian | RSS kelompok setiap **100 ms**, memory PSI setiap **1 detik**; idle baseline **30 detik**, idle pascabeban **30 detik** disetujui sebagai kandidat rencana. Sampling headroom 100 ms dan **3 pengulangan** proses baru berurutan tetap **PROPOSED**. | Menyeimbangkan overhead/observasi, bukan jaminan menangkap spike. Jumlah pengulangan, volume/durasi trafik belum diputuskan; kesamaan tiga proses E1 bukan dasar p95/p99. |
| Swap — APPROVED FOR TEST PLANNING | Stop jika aktivitas swap meningkat. **PROPOSED:** deteksi kenaikan `pswpin` atau `pswpout` pada interval 1 detik. | Tindakan stop disetujui sebagai kandidat; detail counter/interval belum final. Kenaikan global dapat berasal dari layanan lain, bukan bukti backend penyebabnya. |

Headroom efektif diusulkan sebagai minimum MemAvailable Linux dan sisa batas cgroup finite relevan yang terlihat (`limit − current`, konversi ke MiB). Jika tidak ada batas finite yang terlihat, gunakan MemAvailable sambil menandai ancestor tersembunyi UNKNOWN. Ini bukan RAM bebas Windows atau reserve backend dan tidak menggantikan perencanaan PostgreSQL/WSL/Docker. Jangan menjumlah headroom dengan anggaran backend. Pembacaan wajib yang gagal/malformed atau tidak dapat menelusuri cakupan kelompok menghentikan evaluasi; ketidaktersediaan PSI memblokir uji dengan kebijakan ini sampai pemilik menyetujui rencana alternatif.

PSI di atas menggunakan **selisih counter kumulatif `total` antarsnapshot**, bukan `avg10`, bukan utilisasi memori, dan bukan penjumlahan `some + full`. Catat waktu jendela aktual; jendela hilang/reset counter/gagal baca tidak boleh dianggap delta nol. `avg10` hanya konteks rata-rata bergulir. Guard 1 detik dapat terlambat terhadap lonjakan singkat; tidak menjamin bebas OOM. Stop pada peningkatan aktivitas swap sudah **APPROVED FOR TEST PLANNING**; detail deteksi satu jendela 1 detik masih usulan pada tabel. Bila counter wajib tidak tersedia, usulan tindakan adalah menunda uji, bukan melewati guard.

**Risiko false positive PSI (perlu validasi).** PSI yang direncanakan berasal dari observasi global Linux/WSL, bukan backend saja. PostgreSQL, Vite, Docker, IDE, proses lain yang terlihat pada kernel tersebut, dan collector sendiri dapat berkontribusi. Stall terkait I/O saat reclaim, page cache, atau swap-in proses lain, granularitas accounting kernel, dan balloon/reclaim memori VM WSL dari sisi host dapat memengaruhi observasi; kontribusi spesifik belum diketahui. Tekanan pada proses Windows/VM Docker lain juga tidak otomatis tercakup counter WSL. Kenaikan PSI **tidak dengan sendirinya membuktikan kekurangan RAM backend**. Bila pemicu usulan kelak disetujui dan tercapai, hentikan secara konservatif, catat jendela/counter/beban pendamping, lalu tinjau; jangan langsung mengatribusikan sebab pada backend atau menurunkan parameter keamanan.

Dengan kandidat reserve 128 MiB yang disetujui untuk rencana uji dan satu operasi kandidat, ruang parametrik bagi `B_api + B_dbclient + B_app + O_argon` menjadi **320 MiB** (512 − 128 − 64). Ini hanya envelope hipotetis, bukan alokasi terukur atau keputusan kapasitas. Tidak mengurangi RSS inklusif dua kali.

## Rencana baseline backend yang tersedia saat ini (T01, belum dijalankan)

**VERIFIED — inspeksi statis repositori, bukan runtime.** [main.py](../backend/main.py) membuat FastAPI dan memasang [router health](../backend/app/health.py) pada `/api/v1`. Health hanya menghasilkan `status: ok`, tanpa query DB, pool SQLAlchemy, atau Argon2. [Manifest](../backend/pyproject.toml) mencantumkan SQLAlchemy/psycopg dan FastAPI, tetapi keberadaan dependensi tidak membuktikan pool terinisialisasi. Baseline yang dapat direncanakan sekarang adalah T01 health-only: hanya acuan minimum komponen yang ada, **bukan baseline T02**, dan bukan batas bawah numerik T02 yang terjamin pada konfigurasi berbeda.

[README](../README.md#menjalankan-di-wsl-ubuntu) mendokumentasikan `python -m uvicorn main:app --host 127.0.0.1 --port 8000` dari direktori backend. Tidak ada flag `--workers` atau `--reload` pada perintah tersebut.

**VERIFIED — pembacaan source Uvicorn 0.58.0 di `backend/.venv` (bukan runtime).** `--reload` bawaan `False`, `--workers` bawaan `None` dan menjadi 1 bila kosong. Jika `--workers` kosong, Uvicorn membaca `WEB_CONCURRENCY` dari environment. Perintah Click memakai prefix `UVICORN`, sehingga variabel `UVICORN_*` juga dapat memengaruhi opsi. Dengan `workers=1` dan tanpa reload, source memanggil `server.run()` langsung, tanpa supervisor. Dengan reload atau `workers>1`, source memakai `ChangeReload` atau `Multiprocess`, yaitu proses induk beserta proses anak. Jumlah proses **aktual** pada sesi pengukuran tetap **UNKNOWN** sampai diamati, karena environment pemilik belum diperiksa. Tidak ada perintah startup dijalankan.

[Compose](../compose.yaml) hanya mendefinisikan layanan DB `postgres:15-alpine`; tidak mengatur proses API. **Dikonfirmasi pemilik (2026-12-28):** Docker Engine terpasang native di WSL Ubuntu, bukan Docker Desktop. Proses container PostgreSQL berbagi kernel WSL, sehingga memengaruhi MemAvailable dan PSI global, tetapi bukan bagian tree backend. Frontend Vite belum memiliki manifest/config yang tercatat di repositori pada inspeksi ini; tidak berarti proses Vite pasti tidak berjalan di host.

### Urutan observasi yang direncanakan

1. **Identifikasi cakupan lebih dahulu:** mulai dari PID launcher backend yang dikonfirmasi pemilik, cocokkan command line tanpa merekam rahasia dan waktu mulai proses, telusuri tree turunannya. Tentukan worker, supervisor/reloader parent-child dan multiprocess worker dari keadaan aktual, bukan nama proses saja. Catat PID reuse/churn/reload overlap; status tidak lengkap memblokir klaim agregat.
2. **RSS agregat:** baca `VmRSS` dari `/proc/<pid>/status` untuk seluruh kelompok backend pada setiap sweep 100 ms; jumlahkan dalam sweep tersebut lalu simpan maksimum jumlah, bukan jumlah peak per-PID lintas-waktu. Satuan KiB dikonversi konsisten ke MiB. Metode sweep rinci tetap usulan seperti di bawah.
3. **PSS diagnostik:** bila diizinkan dan dapat dibaca, ambil `Pss` dari `/proc/<pid>/smaps_rollup` dan jumlahkan pada jendela yang dicatat. Jika akses tidak tersedia, tandai **UNAVAILABLE**, jangan mengganti nol atau mencari jalan melewati izin. Frekuensi baca PSS masih perlu dipilih agar tidak mengganggu sampling RSS.
4. **Konteks host/WSL:** rekam MemAvailable, `/proc/vmstat` `pswpin`/`pswpout`, memory PSI, serta `memory.current`/`memory.max` cgroup relevan yang terlihat. Jangan mengubah cgroup atau layanan. Memori sisi Windows **UNKNOWN** kecuali pemilik menyediakan data; jangan menyamakan MemAvailable Linux dengan RAM bebas Windows.
5. **Fase baseline:** pisahkan startup (sejak launcher, sejauh teramati), idle siap-layan 30 detik, permintaan health serial dengan jumlah **OPEN DECISION**, lalu idle 30 detik. Jumlah pengulangan masih usulan, belum izin menjalankan trafik. Catat apakah fase idle/health menggunakan worker/reloader yang sama; tanpa data startup jangan mengklaim peak startup tertangkap.
6. **Pemisahan pendamping:** PostgreSQL dan frontend tidak masuk agregat backend. Verifikasi lewat tree/identitas launcher/namespace yang terlihat, bukan mengecualikan semua nama `postgres`/`node` tanpa konteks. Catat status PostgreSQL sebagai pendamping dan dampaknya ke host secara terpisah; apakah mengukur dengan DB berjalan masih keputusan pemilik. Tidak menyalakan/mematikan DB atau Vite untuk dokumen ini.

**PROPOSED — lokasi collector:** `benchmarks/backend_memory/collect.py` (belum dibuat). Pembuatan skrip baru membutuhkan persetujuan eksplisit tersendiri; tidak mengubah skrip benchmark Argon2. Collector eksternal dan metode health request perlu ditinjau sebelum implementasi; tidak ada instalasi dependensi yang diusulkan otomatis.

### Metode pengukuran lanjutan dan batas interpretasi

1. Setelah detail metode dan izin eksekusi tersendiri disetujui, catat revisi kode, versi runtime/dependensi, konfigurasi worker/reload/thread, pool dan batas koneksi, serta kelompok PID yang diukur. Jangan mencatat rahasia, DSN, sandi, hash, cookie, atau token.
2. Gunakan environment lokal yang disiapkan pemilik. Baseline health T01 tidak membutuhkan DB; status DB pendamping mengikuti keputusan pemilik. Jika kelak menguji operasi DB/T02, gunakan DB khusus tes dan data sintetis, bukan DB pengguna. Catat headroom WSL/cgroup yang terlihat, beban host dan proses pendamping; batas yang tidak terlihat ditandai UNKNOWN. Jangan mengubah Docker/WSL atau memasang dependensi untuk pengukuran tanpa izin.
3. Untuk T01 saat ini hanya ukur fase startup/idle/health/idle yang direncanakan di atas. Fase koneksi/pool DB terinisialisasi dan login Argon2 merupakan pekerjaan lanjutan setelah kode serta izin implementasi/pengukurannya tersedia; jangan membuatnya agar baseline T01 tampak mewakili T02.
4. Rekam VmRSS per PID bertimestamp sesuai interval usulan serta peak/high-water per proses sebagai diagnostik. Peak kumulatif startup tidak boleh diklaim sebagai peak fase login; sampling dapat melewatkan lonjakan singkat. Catat lama sweep dan keterlambatan sampel; bila sweep tidak selesai dalam interval 100 ms, hentikan dan tinjau metode, jangan menganggap data memenuhi rancangan.
5. **Metrik utama usulan untuk keputusan stop 384 MiB adalah jumlah RSS seluruh PID backend pada setiap sweep**, lalu maksimum jumlah tersebut sepanjang fase. Bukan penjumlahan peak individual. Snapshot lintas-PID tidak atomik: usahakan satu jendela waktu bersama dan catat skew, sehingga hasil tetap estimasi konservatif terhadap halaman bersama, bukan peak fisik unik yang terjamin. Temukan ulang supervisor/reloader, worker dan anak setiap sweep; gunakan PID beserta waktu mulai untuk membedakan reuse. Worker lama dan baru yang hidup bersamaan saat reload sama-sama dihitung. PID muncul/hilang, subtree tidak terlacak atau akses hilang ditandai sampel tidak lengkap dan menghentikan evaluasi sampai cakupan diverifikasi; jangan menganggap proses hilang bermemori nol. Proses sangat singkat tetap dapat terlewat.
   Agregat PSS pada jendela sama boleh dicatat sebagai diagnostik untuk pembagian halaman bersama, bukan pengganti RSS saat menentukan lulus/stop. Jika **sudah ada** cgroup khusus backend dengan membership terverifikasi, catat `memory.current`/`memory.peak` terpisah: charge tersebut dapat mencakup page cache/kernel dan bukan RSS/PSS. Jangan membuat/mengubah cgroup, limit, WSL, atau Docker. Jangan berganti metrik untuk menghindari ambang; perpindahan metrik memerlukan persetujuan kebijakan baru. Collector eksternal dicatat terpisah; overhead instrumentasi in-process tetap inklusif.
6. Laporan akhir memisahkan baseline, peak inklusif, RSS setelah idle kembali, overhead observasi, headroom host, dan status UNKNOWN. Tidak mengurangkan dua snapshot untuk mengklaim ukuran allocator/komponen yang telah terisolasi.

### Risiko pengukuran

- Sampling 100 ms dapat melewatkan spike pendek dan proses berumur singkat; sweep multi-PID tidak atomik. Reserve tidak menjamin spike tertampung sebelum stop teramati.
- Penjumlahan RSS menghitung halaman bersama beberapa kali; agregat PSS membantu konteks, bukan alasan mengganti metrik stop. Page cache yang tidak dipetakan ke proses serta charge kernel/cgroup tidak seluruhnya tercermin RSS.
- Membaca `smaps_rollup` membutuhkan izin dan waktu; overhead collector, request generator dan instrumentasi dapat mengubah latensi/RSS/PSI. Interval PSS belum ditetapkan. Kegagalan akses PSS berbeda dari kegagalan metrik utama wajib.
- Retensi allocator setelah permintaan bukan otomatis memory leak. Peak startup atau impor tidak boleh disebut baseline idle; simpan fase secara terpisah.
- WSL dan Windows memiliki visibilitas berbeda; memori sisi Windows tidak terlihat dari `/proc` WSL. Dengan Docker native di WSL, container PostgreSQL yang berjalan ikut memengaruhi MemAvailable dan PSI global meski tidak ada di tree backend. Ketiadaan PID PostgreSQL di tree bukan bukti DB mati.
- Health-only tidak melatih pool DB, sesi, limiter, Argon2/verifikasi/rehash maupun modul T02. Hasil hanya baseline T01, bukan bukti kelayakan 512 MiB untuk T02 atau parameter keamanan final.

## B1 — rencana implementasi baseline memori T01 (DESIGN ONLY, belum dijalankan)

**B1 EXECUTION: NOT AUTHORIZED. E2: NOT AUTHORIZED. T02: BLOCKED.** Semua angka kebijakan di bawah mengikuti kandidat **APPROVED FOR TEST PLANNING** di atas. Ambang PSI tetap **PROPOSED**. Tidak ada yang divalidasi sebagai jaminan keselamatan.

### Temuan repositori (VERIFIED, inspeksi statis)

| Temuan | Sumber |
|---|---|
| Health adalah `def health()` sinkron yang hanya mengembalikan `status: ok`. Tidak ada impor atau pemakaian SQLAlchemy, psycopg, engine, sesi, `lifespan` maupun Argon2 di `main.py` dan `app/health.py`. | [main.py](../backend/main.py), [health.py](../backend/app/health.py) |
| `app/` hanya berisi `__init__.py` dan `health.py`. Tidak ada modul T02. | pemeriksaan direktori |
| README mendokumentasikan `python -m uvicorn main:app --host 127.0.0.1 --port 8000` dari `backend/`. | [README](../README.md#menjalankan-di-wsl-ubuntu) |
| `.venv` backend memuat dist-info Uvicorn 0.58.0, FastAPI 0.168.5, Starlette 1.11.2, uvloop 0.24.0, httptools 0.9.0. Keberadaan paket bukan bukti loop atau protokol yang dipakai saat runtime. | `backend/.venv/.../site-packages` |
| Compose hanya mendefinisikan layanan `db`. Tidak ada layanan API. Repositori belum memuat `vite.config.*` maupun `package.json` frontend. | [compose.yaml](../compose.yaml) |
| Konfigurasi lokal yang konsisten dengan dokumen: backend `127.0.0.1:8000`, prefix `/api/v1`, frontend `localhost:5173` (APPROVED di keputusan proyek). | [DECISIONS.md](DECISIONS.md) |

**Konsekuensi.** Karena health tidak menyentuh PostgreSQL dan SQLAlchemy/psycopg bahkan tidak diimpor, B1 **diusulkan berjalan tanpa PostgreSQL**. Hasil B1 hanya mewakili baseline Python + FastAPI + Uvicorn untuk satu endpoint. Hasil itu **tidak** mencakup biaya impor/pool SQLAlchemy, autentikasi, sesi, limiter, Argon2, atau modul T02 mana pun, sehingga **bukan baseline T02** dan bukan bukti 512 MiB cukup untuk T02. Handler `def` sinkron dijalankan FastAPI melalui threadpool; jumlah thread dan memorinya **UNKNOWN**. Tidak ada perintah Docker dijalankan atau diperlukan untuk B1.

### Metodologi B1 (PROPOSED, belum disetujui untuk eksekusi)

| Parameter | Kandidat | Status |
|---|---|---|
| Jumlah run | 3 run independen, masing-masing proses backend baru. Jeda antarrun dan urutan: OPEN. | PROPOSED |
| Fase per run | preflight, startup, idle 30 s, 10 request health serial, idle 30 s, shutdown, verifikasi pembersihan | idle 30 s: APPROVED FOR TEST PLANNING. Sisanya PROPOSED |
| Request health | 10 request berurutan. Request berikutnya menunggu respons sebelumnya. Spasi antarrequest (usulan 1 s agar tiap jendela PSI memuat paling banyak satu request) dan penanganan respons non-200: OPEN. | PROPOSED |
| Sampling | RSS agregat dan MemAvailable tiap 100 ms. PSI memori/CPU dan `pswpin`/`pswpout` tiap 1 s. Frekuensi PSS: OPEN (usulan tiap 1 s bersama PSI, karena `smaps_rollup` lebih mahal). | RSS 100 ms dan PSI 1 s: APPROVED FOR TEST PLANNING. Lainnya PROPOSED |
| Perkiraan durasi | tiap run kira-kira 60 s idle + 10 request + startup/shutdown. Tiga run kira-kira beberapa menit. Angka pastinya baru ada setelah pengukuran. | ESTIMATED |

**Pemisahan metrik.** Metrik **proses** (milik tree backend): jumlah `VmRSS` per sweep, jumlah `Pss`, jumlah proses, jumlah thread, `ru_*`/`/proc/<pid>/stat` bila diperlukan. Metrik **WSL global** (bukan milik backend): `MemAvailable`, `pswpin`/`pswpout`, memory dan CPU PSI, `memory.current`/`memory.max` cgroup yang terlihat. Laporan harus menyajikan keduanya di tabel terpisah dan tidak mengatribusikan metrik global ke backend.

**Perhitungan.** Pada tiap sweep: `rss_sum = Σ VmRSS` seluruh PID dalam tree pada sweep itu. Per fase dilaporkan `max(rss_sum)`, median `rss_sum`, dan `process_count` minimum/maksimum. **Peak RSS per-PID tidak dijumlahkan.** Agregat PSS dicatat pada jendela yang sama bila terbaca. Selisih `rss_sum − pss_sum` pada jendela yang sama hanya **indikasi kasar** besarnya halaman bersama yang terhitung berulang, bukan ukuran pasti. Perbedaan RSS antara idle awal dan idle akhir dilaporkan sebagai angka deskriptif, tanpa klaim kebocoran memori (retensi allocator juga menghasilkan pola serupa).

### Desain collector (PROPOSED — `benchmarks/backend_memory/collect.py`, belum dibuat)

Pembuatan file memerlukan persetujuan eksplisit. Hanya pustaka standar Python (`os`, `time`, `subprocess`, `json`, `signal`, `urllib.request`, `pathlib`) dan `/proc`. Tidak ada dependensi baru dan tidak ada `psutil`.

1. **Penemuan proses (tanpa pencocokan nama).** Mode utama: collector sendiri menjalankan perintah README memakai interpreter `backend/.venv/bin/python`, dengan direktori kerja `backend/`, sehingga PID akar diketahui dari konstruksi. Mode alternatif (attach) memakai PID akar dari pemilik dan memvalidasinya: cmdline berisi `uvicorn main:app`, `cwd` sama dengan `backend/`, dan socket LISTEN `127.0.0.1:8000` pada inode yang dimiliki PID itu atau turunannya (dicocokkan lewat `/proc/net/tcp` dan `/proc/<pid>/fd`). Nama proses saja tidak pernah dipakai sebagai dasar keanggotaan.
2. **Keanggotaan tree.** Setiap sweep menelusuri turunan PID akar (`/proc/<pid>/task/*/children` bila tersedia, jika tidak memindai `ppid` pada `/proc/*/stat`). Identitas proses adalah pasangan **PID + start time** (field 22 `/proc/<pid>/stat`) dan boot id, sehingga PID yang dipakai ulang tidak tercampur. Supervisor, reloader, worker, dan proses anak masuk bila benar-benar ada. Collector tidak mengasumsikan jumlahnya.
3. **Sweep.** Loop memakai jam monotonik. Tiap sweep membaca `VmRSS` seluruh anggota tree dan `MemAvailable`, lalu mencatat durasi sweep dan skew (selisih waktu pembacaan pertama dan terakhir). Sweep yang tidak selesai dalam 100 ms atau yang tidak lengkap (PID hilang atau tidak terbaca) menghentikan run, mengikuti aturan di atas.
4. **Format data.** JSONL satu event per baris: `run_start` (revisi git dan status kotor pada `backend/`, versi Python/Uvicorn/FastAPI dari `importlib.metadata`, kernel, jumlah CPU, `MemTotal`, perintah persis, nama beserta nilai hanya untuk `WEB_CONCURRENCY` dan `UVICORN_*`, tanpa rahasia), `phase`, `sweep` (timestamp UTC dan monotonik, daftar `{pid, starttime, rss_kib}`, `rss_sum_kib`, `process_count`, `mem_available_kib`, `sweep_ms`, `skew_ms`), `pss`, `host` (PSI total, `pswpin`/`pswpout`), `request` (indeks, status, latensi), `stop`, `run_end`. Nilai tidak tersedia ditulis `null` dengan alasan `UNAVAILABLE`, bukan 0.
5. **Validasi runtime.** Pra-syarat wajib: `VmRSS`, `/proc/meminfo`, `/proc/pressure/memory`, `/proc/vmstat` terbaca, dan versi paket sama dengan yang tercatat di atas. Opsional (tandai `UNAVAILABLE` bila tidak ada): `smaps_rollup`, CPU PSI, cgroup. Sesuai kebijakan sebelumnya, ketiadaan counter wajib **menunda uji**, bukan melewati guard.
6. **Penanganan kegagalan.** Lihat kondisi berhenti di bawah. Setiap penghentian menulis event `stop` berisi alasan, fase, dan nilai pemicu, lalu run diberi tanda **partial**.
7. **Pembersihan.** Collector hanya mengirim sinyal ke proses yang **ia sendiri jalankan**, dan hanya setelah PID plus start time cocok. Urutan: `SIGTERM` ke PID akar, tunggu (batas tunggu usulan 10 s), lalu `SIGKILL` hanya untuk proses turunan yang ia buat dan masih hidup. Pembersihan berjalan di `finally` dan handler `SIGINT`/`SIGTERM`. Pada mode attach, collector tidak pernah menghentikan apa pun. Setelah shutdown, collector memverifikasi semua PID hilang dan port 8000 bebas, lalu mencatatnya.
8. **Reprodusibilitas.** Satu perintah dengan argumen eksplisit, tanpa berkas konfigurasi tersembunyi. Seluruh parameter (interval, jumlah request, ambang) dicatat di `run_start`. Lokasi penyimpanan data mentah (JSONL di repositori atau hanya ringkasan di laporan) dan apakah direktori hasil perlu diabaikan Git: OPEN, karena mengubah `.gitignore` di luar cakupan tugas ini.

### Rencana keselamatan sumber daya (kandidat, bukan jaminan)

**Preflight (semuanya wajib sebelum backend dijalankan).**
- Port `127.0.0.1:8000` bebas. Jika ada listener lain, **berhenti dan laporkan**. Jangan menghentikan proses tersebut.
- Tidak ada proses `uvicorn` atau proses dengan `cwd` di `backend/` yang sudah berjalan. Hasilnya hanya dilaporkan, tidak pernah dimatikan.
- Layanan pendamping terdeteksi hanya lewat `/proc` (listener 5173 dan 5432, proses Docker, proses `node`) sebagai informasi konteks. Tidak memanggil CLI Docker, tidak menyalakan atau mematikan kontainer.
- `MemAvailable` dan headroom efektif lebih dari 256 MiB, counter swap terbaca, PSI memori terbaca, dan tidak ada aktivitas swap pada jendela 1 s sebelum mulai.

**Kondisi berhenti.** Berhenti tanpa retry otomatis dan tanpa melanjutkan ke run berikutnya bila:

| Kondisi | Status |
|---|---|
| `rss_sum` kelompok backend ≥ 384 MiB | APPROVED FOR TEST PLANNING |
| Headroom host efektif ≤ 256 MiB | APPROVED FOR TEST PLANNING |
| `pswpin` atau `pswpout` naik antar jendela 1 s | APPROVED FOR TEST PLANNING (detail jendela: PROPOSED) |
| Delta `total` memory PSI `full` > 0 pada satu jendela 1 s | PROPOSED |
| Delta `total` memory PSI `some` > 0 pada dua jendela 1 s berurutan | PROPOSED |
| Bacaan wajib gagal atau malformed, sweep melebihi 100 ms, atau tree tidak lengkap | PROPOSED |
| Request health gagal, timeout, atau bukan 200 | PROPOSED |
| Listener tak terduga pada port 8000 atau PID anggota tree yang hilang di luar shutdown yang direncanakan | PROPOSED |

**Data parsial.** Run yang berhenti disimpan lengkap sampai titik berhenti dan ditandai **partial**. Run itu tidak dihapus, tidak dimasukkan ke statistik run lengkap, dan tidak diulang otomatis. Keputusan mengulang ada pada pemilik. PSI yang naik dicatat dan ditinjau tanpa atribusi otomatis ke backend (lihat risiko false positive di atas).

**Batas klaim.** Ambang di atas adalah kandidat konservatif yang belum dikalibrasi. Sampling bukan batas keras OS, dan overshoot di antara dua sweep tetap mungkin. B1 tidak membuktikan keamanan konkurensi.

### Persetujuan yang diperlukan sebelum B1 dapat dijalankan

1. Izin membuat `benchmarks/backend_memory/collect.py` (lokasi dan desain di atas).
2. Izin menjalankan B1 secara terpisah dari persetujuan perencanaan ini.
3. Konfirmasi B1 berjalan tanpa PostgreSQL dan tanpa Vite.
4. Parameter OPEN: spasi antarrequest, perlakuan respons non-200, frekuensi PSS, jeda antarrun, batas tunggu shutdown, lokasi penyimpanan data mentah.
5. Validasi pemicu PSI `full` dan `some` setelah meninjau false positive.
6. Cara menjalankan backend: collector menjalankannya sendiri (mode utama), atau Anda yang menjalankannya dan collector hanya attach.
7. Nilai `WEB_CONCURRENCY` dan `UVICORN_*` pada shell pengukuran, agar konfigurasi aktual dapat dicatat.

## PROPOSED — kriteria keselamatan konkurensi (belum diuji)

- Mulai dari satu operasi aktif hanya setelah baseline tersedia, detail rencana divalidasi dan eksekusi disetujui; persetujuan kandidat reserve saja belum cukup. Peningkatan konkurensi memerlukan rencana dan izin terpisah. Tidak ada E2 atau uji paralel dalam tugas ini.
- Tetapkan batas operasi aktif global lintas-worker dan batas antrean sebelum uji; limiter kegagalan per akun/IP bukan pembatas memori global. Mekanisme pembatasan belum dipilih atau diimplementasikan.
- Ukur peak kelompok backend inklusif terhadap anggaran beserta reserve, serta headroom host secara terpisah. Anggaran backend yang terpenuhi tidak membuktikan host aman saat PostgreSQL/layanan lain aktif.
- Sepakati ambang penghentian sebelum uji untuk headroom, eskalasi memory PSI/swap, dan batas waktu/latensi. Jika observasi wajib tidak tersedia, guard gagal, anggaran terlampaui, terjadi OOM/error atau tekanan meningkat melewati ambang, hentikan dan tinjau; jangan retry otomatis atau menaikkan beban. Jangan sengaja memicu OOM.
- Kriteria penerimaan juga memerlukan target latensi login termasuk antrean/DB, respons saat overload, pemulihan memori, dan perilaku expiry reservasi. Tanpa nilai target serta bukti uji, status tetap **belum tervalidasi**, bukan konkurensi aman.

## Keputusan pemilik yang masih diperlukan

1. Apakah pemicu PSI `full` satu jendela 1 detik dan `some` dua jendela 1 detik layak setelah meninjau false positive? Keduanya tetap PROPOSED; jangan menganggap persetujuan sampling PSI sebagai persetujuan pemicu.
2. Apakah boleh membuat collector pada lokasi usulan? Detail sweep/incomplete-data, pemisahan collector, frekuensi PSS/headroom serta interval deteksi swap masih perlu tinjauan. Belum ada file collector dibuat.
3. B1 mengusulkan 10 request health serial dan 3 run, tanpa PostgreSQL karena health tidak memakai DB (lihat [B1](#b1--rencana-implementasi-baseline-memori-t01-design-only-belum-dijalankan)). Apakah Anda menyetujui B1 tanpa PostgreSQL? Docker native di WSL sudah dikonfirmasi pemilik. Catat konfigurasi worker/reloader aktual sebelum memilih variasi uji.
4. Apakah dan kapan eksekusi baseline T01 diizinkan? Persetujuan kandidat numerik bukan izin memulai backend/DB, menjalankan collector atau mengirim trafik.
5. Untuk T02 kelak: target latensi login termasuk antrean, beban/konkurensi, pool DB, batas antrean/overload, dan kriteria pemulihan masih terbuka.

## Kesiapan T02

**BLOCKED**, sebagaimana [keputusan proyek](DECISIONS.md): parameter hashing final masih menunggu target latensi, asumsi konkurensi, kalibrasi kandidat terhadap pengukuran backend dan bukti uji; transaksi/finalisasi reservasi masih PROPOSED, durasi reservasi serta respons setelah expiry belum diputuskan. Nama role lokal, mekanisme kredensial dan hak DML runtime, serta variabel environment frontend juga masih terbuka pada catatan keputusan. Uji role runtime/proxy/sesi belum digantikan oleh baseline memori. Penyelesaian spesifikasi dan instruksi implementasi tersendiri tetap diperlukan. [Rancangan limiter](security.md#pembatas-login-di-postgresql)

Parameter Argon2 final dan implementasi T02 tetap **BLOCKED**. Dokumen ini tidak mengubah status tugas menjadi selesai atau mengizinkan perubahan kode, dependensi, layanan, maupun konfigurasi sistem.
