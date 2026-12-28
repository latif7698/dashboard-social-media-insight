# Benchmark lokal Argon2id

**VERIFIED** — 2026-12-27T07:13:26+00:00.

| Lingkungan dan parameter | Nilai |
|---|---|
| Sistem | Ubuntu 24.04.5 LTS, 6.6.87.2-microsoft-standard-WSL2, x86_64 |
| Interpreter khusus benchmark | Python 3.12.3, argon2-cffi 25.1.0 |
| MemAvailable WSL sebelum setup | 1,889,380 KiB |
| Memori tersedia setelah memperhitungkan batas cgroup v2 yang terlihat | 1,889,380 KiB |
| Profil dan versi algoritme | RFC_9106_LOW_MEMORY, Argon2id v19 |
| Memory cost, time cost, parallelism | 65536 KiB, 3 iterasi, 4 lane |
| Salt dan panjang hash | 16 dan 32 byte |

**VERIFIED — metode.** Dari direktori benchmark, jalankan `.venv/bin/python -IB benchmark.py`.
Satu proses membuat satu sandi sintetis acak dan satu hash dengan
`PasswordHasher.from_parameters`. Parameter dibaca kembali dari hash.
Setelah setup, lima pemanggilan `verify` yang sukses diukur berurutan dengan
`time.perf_counter()`. Konkurensi permintaan tepat satu. Lane adalah parameter internal algoritme.

| Verifikasi sukses | Latensi (ms) |
|---|---:|
| 1 | 5629.982 |
| 2 | 622.330 |
| 3 | 119.674 |
| 4 | 112.556 |
| 5 | 110.677 |

**VERIFIED.** Median 119.674 ms, minimum 110.677 ms,
maksimum 5629.982 ms. Lima dari lima sukses. Satu pemeriksaan
negatif tambahan menghasilkan `VerifyMismatchError` dalam 114.912 ms,
di luar statistik lima sampel.

| RSS proses Linux | KiB |
|---|---:|
| Saat ini, sesudah hashing dan sebelum verifikasi pertama (VmRSS) | 21,572 |
| Puncak kumulatif hingga akhir setup (ru_maxrss) | 87,040 |
| Puncak kumulatif hingga pemeriksaan negatif selesai (ru_maxrss) | 87,040 |

**UNKNOWN — keterbatasan.** RSS mencakup Python, pustaka native dan alokasi lain.
Puncak kumulatif dapat berasal dari hashing awal. VmRSS adalah cuplikan dari
/proc dan dapat bersifat perkiraan. Angka tersebut tidak mengisolasi memori
Argon2id. Lima sampel pada satu host dipengaruhi penjadwalan WSL dan beban
host. Latensi login ujung ke ujung dan kebutuhan memori untuk login paralel belum diukur.

**PROPOSED.** Ulangi seri serial pada beban host yang dicatat setelah pemilik
menetapkan target latensi dan anggaran RAM. Parameter produksi belum dipilih.


## Evaluasi tiga proses baru

**VERIFIED.** Tiga proses dijalankan berurutan menggunakan environment dan
profil yang sama. Setiap proses menjalankan lima verifikasi sukses serta
pemeriksaan negatif tambahan dari implementasi sebelumnya. Semua pemeriksaan
berhasil sesuai harapan. Sampel awal dipertahankan.

| Seri | Hash ms | Pertama ms | Median ms | Min ms | Maks ms | Rentang sampel 2–5 ms |
|---|---:|---:|---:|---:|---:|---|
| 1 | 338.069 | 134.646 | 744.246 | 75.993 | 1259.596 | 75.993–1259.596 |
| 2 | 115.177 | 87.950 | 87.950 | 83.218 | 91.406 | 83.218–91.406 |
| 3 | 96.778 | 99.464 | 90.764 | 85.508 | 165.245 | 85.508–165.245 |

**INFERENCE.** Lonjakan awal 5629.982 ms dari pengukuran sebelumnya tidak
terulang pada tiga proses ini. Verifikasi pertama tidak menjadi sampel
terlambat dalam satu pun seri. Variasi besar tetap muncul, terutama pada
sampel ketiga hingga kelima seri pertama. Data ini mendukung kesimpulan
bahwa lonjakan pada verifikasi pertama belum konsisten dalam pengamatan ini.

**VERIFIED.** MemAvailable sebelum seri berada pada 1,851,768–1,854,472 KiB.
Baseline RSS berada pada 21,636–21,880 KiB, peak RSS pada 87,168–87,300 KiB.
Affinity mencakup 12 CPU logis. Load average satu menit berubah dari sekitar
0.965 menjadi 1.500 sepanjang seri. Waktu CPU proses mencakup thread internal
Argon2 dan dapat melebihi waktu wall.

**UNKNOWN.** Penyebab lonjakan belum dapat ditentukan. Snapshot load average
dan memori tidak menjelaskan perubahan per verifikasi. Tidak ada pengukuran
beban Windows, frekuensi CPU, atau tekanan memori sepanjang setiap sampel.
Hashing lebih dahulu juga membuat ini bukan pengujian operasi Argon2 pertama
dalam proses. Peak RSS mencakup hashing dan seluruh pemeriksaan.

**PROPOSED.** Pengujian lanjutan diperlukan untuk menjelaskan variasi seri
pertama. Ulangi seri serial terbatas dengan pemantauan CPU dan tekanan memori
per interval setelah disetujui pemilik, mempertahankan parameter yang sama.

### Hasil lengkap seri 1

**VERIFIED** — 2026-12-27T07:30:22+00:00.

| Lingkungan dan parameter | Nilai |
|---|---|
| PID | 4 |
| CPU logis accessibles (affinity) | 12 |
| Load average 1/5/15 min sebelum / sesudah | (0.96533203125, 0.52880859375, 0.54736328125) / (1.36865234375, 0.6201171875, 0.57666015625) |
| CPU proses user / system selama setup dan seluruh pemeriksaan | 8922.760 / 4211.893 ms |
| Waktu wall fase yang sama | 4347.034 ms |
| Waktu hashing saja | 338.069 ms |
| Sistem | Ubuntu 24.04.5 LTS, 6.6.87.2-microsoft-standard-WSL2, x86_64 |
| Interpreter khusus benchmark | Python 3.12.3, argon2-cffi 25.1.0 |
| MemAvailable WSL sebelum setup | 1,853,952 KiB |
| Memori tersedia setelah memperhitungkan batas cgroup v2 yang terlihat | 1,853,952 KiB |
| Profil dan versi algoritme | RFC_9106_LOW_MEMORY, Argon2id v19 |
| Memory cost, time cost, parallelism | 65536 KiB, 3 iterasi, 4 lane |
| Salt dan panjang hash | 16 dan 32 byte |

**VERIFIED — metode.** Dari direktori benchmark, jalankan `.venv/bin/python -IB benchmark.py`.
Satu proses membuat satu sandi sintetis acak dan satu hash dengan
`PasswordHasher.from_parameters`. Parameter dibaca kembali dari hash.
Setelah setup, lima pemanggilan `verify` yang sukses diukur berurutan dengan
`time.perf_counter()`. Konkurensi permintaan tepat satu. Lane adalah parameter internal algoritme.

| Verifikasi sukses | Latensi (ms) |
|---|---:|
| 1 | 134.646 |
| 2 | 75.993 |
| 3 | 744.246 |
| 4 | 987.413 |
| 5 | 1259.596 |

**VERIFIED.** Median 744.246 ms, minimum 75.993 ms,
maksimum 1259.596 ms. Lima dari lima sukses. Satu pemeriksaan
negatif tambahan menghasilkan `VerifyMismatchError` dalam 806.710 ms,
di luar statistik lima sampel.

| RSS proses Linux | KiB |
|---|---:|
| Saat ini, sesudah hashing dan sebelum verifikasi pertama (VmRSS) | 21,880 |
| Puncak kumulatif hingga akhir setup (ru_maxrss) | 87,296 |
| Puncak kumulatif hingga pemeriksaan negatif selesai (ru_maxrss) | 87,300 |

**VERIFIED.** Sampel 2–5 memiliki median 865.830 ms,
rentang 75.993–1259.596 ms, dan selisih
maksimum–minimum 1183.604 ms.

**UNKNOWN — keterbatasan.** Load average mencakup antrean runnable dan tugas
uninterruptible Linux, bukan persentase utilisasi CPU Windows. CPU proses
adalah akumulasi waktu seluruh thread. Beban Windows dan frekuensi CPU belum diukur.
 RSS mencakup Python, pustaka native dan alokasi lain.
Puncak kumulatif dapat berasal dari hashing awal. VmRSS adalah cuplikan dari
/proc dan dapat bersifat perkiraan. Angka tersebut tidak mengisolasi memori
Argon2id. Lima sampel pada satu host dipengaruhi penjadwalan WSL dan beban
host. Latensi login ujung ke ujung dan kebutuhan memori untuk login paralel belum diukur.

**PROPOSED.** Ulangi seri serial pada beban host yang dicatat setelah pemilik
menetapkan target latensi dan anggaran RAM. Parameter produksi belum dipilih.

### Hasil lengkap seri 2

**VERIFIED** — 2026-12-27T07:30:26+00:00.

| Lingkungan dan parameter | Nilai |
|---|---|
| PID | 341 |
| CPU logis accessibles (affinity) | 12 |
| Load average 1/5/15 min sebelum / sesudah | (1.36865234375, 0.6201171875, 0.57666015625) / (1.36865234375, 0.6201171875, 0.57666015625) |
| CPU proses user / system selama setup dan seluruh pemeriksaan | 1044.622 / 277.406 ms |
| Waktu wall fase yang sama | 642.699 ms |
| Waktu hashing saja | 115.177 ms |
| Sistem | Ubuntu 24.04.5 LTS, 6.6.87.2-microsoft-standard-WSL2, x86_64 |
| Interpreter khusus benchmark | Python 3.12.3, argon2-cffi 25.1.0 |
| MemAvailable WSL sebelum setup | 1,854,472 KiB |
| Memori tersedia setelah memperhitungkan batas cgroup v2 yang terlihat | 1,854,472 KiB |
| Profil dan versi algoritme | RFC_9106_LOW_MEMORY, Argon2id v19 |
| Memory cost, time cost, parallelism | 65536 KiB, 3 iterasi, 4 lane |
| Salt dan panjang hash | 16 dan 32 byte |

**VERIFIED — metode.** Dari direktori benchmark, jalankan `.venv/bin/python -IB benchmark.py`.
Satu proses membuat satu sandi sintetis acak dan satu hash dengan
`PasswordHasher.from_parameters`. Parameter dibaca kembali dari hash.
Setelah setup, lima pemanggilan `verify` yang sukses diukur berurutan dengan
`time.perf_counter()`. Konkurensi permintaan tepat satu. Lane adalah parameter internal algoritme.

| Verifikasi sukses | Latensi (ms) |
|---|---:|
| 1 | 87.950 |
| 2 | 83.218 |
| 3 | 86.337 |
| 4 | 89.420 |
| 5 | 91.406 |

**VERIFIED.** Median 87.950 ms, minimum 83.218 ms,
maksimum 91.406 ms. Lima dari lima sukses. Satu pemeriksaan
negatif tambahan menghasilkan `VerifyMismatchError` dalam 88.795 ms,
di luar statistik lima sampel.

| RSS proses Linux | KiB |
|---|---:|
| Saat ini, sesudah hashing dan sebelum verifikasi pertama (VmRSS) | 21,636 |
| Puncak kumulatif hingga akhir setup (ru_maxrss) | 87,168 |
| Puncak kumulatif hingga pemeriksaan negatif selesai (ru_maxrss) | 87,168 |

**VERIFIED.** Sampel 2–5 memiliki median 87.878 ms,
rentang 83.218–91.406 ms, dan selisih
maksimum–minimum 8.188 ms.

**UNKNOWN — keterbatasan.** Load average mencakup antrean runnable dan tugas
uninterruptible Linux, bukan persentase utilisasi CPU Windows. CPU proses
adalah akumulasi waktu seluruh thread. Beban Windows dan frekuensi CPU belum diukur.
 RSS mencakup Python, pustaka native dan alokasi lain.
Puncak kumulatif dapat berasal dari hashing awal. VmRSS adalah cuplikan dari
/proc dan dapat bersifat perkiraan. Angka tersebut tidak mengisolasi memori
Argon2id. Lima sampel pada satu host dipengaruhi penjadwalan WSL dan beban
host. Latensi login ujung ke ujung dan kebutuhan memori untuk login paralel belum diukur.

**PROPOSED.** Ulangi seri serial pada beban host yang dicatat setelah pemilik
menetapkan target latensi dan anggaran RAM. Parameter produksi belum dipilih.

### Hasil lengkap seri 3

**VERIFIED** — 2026-12-27T07:30:27+00:00.

| Lingkungan dan parameter | Nilai |
|---|---|
| PID | 678 |
| CPU logis accessibles (affinity) | 12 |
| Load average 1/5/15 min sebelum / sesudah | (1.36865234375, 0.6201171875, 0.57666015625) / (1.49951171875, 0.65966796875, 0.58984375) |
| CPU proses user / system selama setup dan seluruh pemeriksaan | 1073.918 / 456.546 ms |
| Waktu wall fase yang sama | 716.572 ms |
| Waktu hashing saja | 96.778 ms |
| Sistem | Ubuntu 24.04.5 LTS, 6.6.87.2-microsoft-standard-WSL2, x86_64 |
| Interpreter khusus benchmark | Python 3.12.3, argon2-cffi 25.1.0 |
| MemAvailable WSL sebelum setup | 1,851,768 KiB |
| Memori tersedia setelah memperhitungkan batas cgroup v2 yang terlihat | 1,851,768 KiB |
| Profil dan versi algoritme | RFC_9106_LOW_MEMORY, Argon2id v19 |
| Memory cost, time cost, parallelism | 65536 KiB, 3 iterasi, 4 lane |
| Salt dan panjang hash | 16 dan 32 byte |

**VERIFIED — metode.** Dari direktori benchmark, jalankan `.venv/bin/python -IB benchmark.py`.
Satu proses membuat satu sandi sintetis acak dan satu hash dengan
`PasswordHasher.from_parameters`. Parameter dibaca kembali dari hash.
Setelah setup, lima pemanggilan `verify` yang sukses diukur berurutan dengan
`time.perf_counter()`. Konkurensi permintaan tepat satu. Lane adalah parameter internal algoritme.

| Verifikasi sukses | Latensi (ms) |
|---|---:|
| 1 | 99.464 |
| 2 | 165.245 |
| 3 | 90.764 |
| 4 | 89.438 |
| 5 | 85.508 |

**VERIFIED.** Median 90.764 ms, minimum 85.508 ms,
maksimum 165.245 ms. Lima dari lima sukses. Satu pemeriksaan
negatif tambahan menghasilkan `VerifyMismatchError` dalam 89.026 ms,
di luar statistik lima sampel.

| RSS proses Linux | KiB |
|---|---:|
| Saat ini, sesudah hashing dan sebelum verifikasi pertama (VmRSS) | 21,752 |
| Puncak kumulatif hingga akhir setup (ru_maxrss) | 87,168 |
| Puncak kumulatif hingga pemeriksaan negatif selesai (ru_maxrss) | 87,168 |

**VERIFIED.** Sampel 2–5 memiliki median 90.101 ms,
rentang 85.508–165.245 ms, dan selisih
maksimum–minimum 79.737 ms.

**UNKNOWN — keterbatasan.** Load average mencakup antrean runnable dan tugas
uninterruptible Linux, bukan persentase utilisasi CPU Windows. CPU proses
adalah akumulasi waktu seluruh thread. Beban Windows dan frekuensi CPU belum diukur.
 RSS mencakup Python, pustaka native dan alokasi lain.
Puncak kumulatif dapat berasal dari hashing awal. VmRSS adalah cuplikan dari
/proc dan dapat bersifat perkiraan. Angka tersebut tidak mengisolasi memori
Argon2id. Lima sampel pada satu host dipengaruhi penjadwalan WSL dan beban
host. Latensi login ujung ke ujung dan kebutuhan memori untuk login paralel belum diukur.

**PROPOSED.** Ulangi seri serial pada beban host yang dicatat setelah pemilik
menetapkan target latensi dan anggaran RAM. Parameter produksi belum dipilih.


## E1 — verifikasi pada tiga proses baru, tanpa hashing lokal

**VERIFIED — metode.** Satu generator terpisah membuat sandi/hash sintetis; hanya pipe stdin/stdout membawa pasangan yang sama ke tiga worker baru. Setiap worker tepat lima verify, serial, tanpa warmup/pemeriksaan negatif. Jeda eksperimen 10 detik setelah worker selesai sebelum worker berikutnya. Tidak ada kredensial ditulis ke laporan/disk oleh skrip.

**VERIFIED — guard sebelum eksekusi.** Python 3.12.3, argon2-cffi 25.1.0, profil RFC_9106_LOW_MEMORY diperiksa; headroom efektif minimal 131072 KiB sebelum generator dan setiap verify, serta sesudah verify. Ini guard konservatif eksperimen, bukan keputusan produksi. PSI hanya observasi, tanpa ambang buatan. Gagal ukur/metode/verifikasi atau memori tidak aman menghentikan seri, tanpa retry.

Data mentah JSONL (waktu UTC; CPU/wall ms, RSS KiB; PSI total mikrodetik, avg berupa persen; delta avg adalah selisih snapshot, bukan utilisasi interval):

```jsonl
{"event": "experiment_start", "timestamp_utc": "2026-12-28T07:04:43.751059+00:00", "environment": {"python": "3.12.3", "argon2_cffi": "25.1.0", "system": "Ubuntu 24.04.5 LTS", "kernel": "6.6.87.2-microsoft-standard-WSL2", "architecture": "x86_64", "prefix": "/mnt/d/10 Proyek Cuan/01-dashboard-sosmed-marketing/dashboard-sosmed-vscode/benchmarks/argon2/.venv", "affinity": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], "parameters": {"type": "Argon2id", "version": 19, "memory_kib": 65536, "time_cost": 3, "parallelism": 4, "salt_len": 16, "hash_len": 32}}, "process_check": {"timestamp_utc": "2026-12-28T07:04:43.008660+00:00", "competing_candidates": [], "scope": "visible /proc command lines; ancestor launchers excluded"}, "memory": {"mem_available_kib": 2858336, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 32210944, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2858336}, "generator": {"pid": 1097, "started_utc": "2026-12-28T07:04:43.556869+00:00", "ended_utc": "2026-12-28T07:04:43.706776+00:00", "hash_ms": 149.805217}}
{"event": "launch", "series": 1, "timestamp_utc": "2026-12-28T07:04:43.771132+00:00", "gap_after_previous_exit_ms": null, "process_check": {"timestamp_utc": "2026-12-28T07:04:43.761123+00:00", "competing_candidates": [], "scope": "visible /proc command lines; ancestor launchers excluded"}}
{"event": "worker_start", "timestamp_utc": "2026-12-28T07:04:44.201070+00:00", "pid": 1200, "baseline_rss_kib": 22528, "baseline_usage": {"user_ms": 163.755, "system_ms": 46.187, "minor_faults": 3309, "major_faults": 0, "voluntary_context_switches": 562, "involuntary_context_switches": 21, "peak_rss_kib": 22528}, "series": 1}
{"event": "sample", "pid": 1200, "sample": 1, "started_utc": "2026-12-28T07:04:44.203007+00:00", "ended_utc": "2026-12-28T07:04:44.331446+00:00", "wall_ms": 128.392637, "success": true, "usage_before": {"user_ms": 163.755, "system_ms": 48.092, "minor_faults": 3310, "major_faults": 0, "voluntary_context_switches": 562, "involuntary_context_switches": 21, "peak_rss_kib": 22528}, "usage_after": {"user_ms": 367.21, "system_ms": 169.20499999999998, "minor_faults": 19721, "major_faults": 0, "voluntary_context_switches": 587, "involuntary_context_switches": 48, "peak_rss_kib": 88192}, "usage_delta": {"user_ms": 203.45499999999998, "system_ms": 121.11299999999999, "minor_faults": 16411, "major_faults": 0, "voluntary_context_switches": 25, "involuntary_context_switches": 27, "peak_rss_kib": 65664}, "rss_before_kib": 22528, "rss_after_kib": 22752, "memory_before": {"mem_available_kib": 2812884, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 44658688, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2812884}, "memory_after": {"mem_available_kib": 2804472, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45047808, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2804472}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:44.202653+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3128687}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:44.331649+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3138725}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 10038}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 1}
{"event": "sample", "pid": 1200, "sample": 2, "started_utc": "2026-12-28T07:04:44.335115+00:00", "ended_utc": "2026-12-28T07:04:44.441911+00:00", "wall_ms": 106.724846, "success": true, "usage_before": {"user_ms": 370.896, "system_ms": 169.244, "minor_faults": 19723, "major_faults": 0, "voluntary_context_switches": 587, "involuntary_context_switches": 48, "peak_rss_kib": 88192}, "usage_after": {"user_ms": 548.679, "system_ms": 236.098, "minor_faults": 36108, "major_faults": 0, "voluntary_context_switches": 614, "involuntary_context_switches": 100, "peak_rss_kib": 88192}, "usage_delta": {"user_ms": 177.78299999999996, "system_ms": 66.85400000000001, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 27, "involuntary_context_switches": 52, "peak_rss_kib": 0}, "rss_before_kib": 22752, "rss_after_kib": 22492, "memory_before": {"mem_available_kib": 2804416, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45047808, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2804416}, "memory_after": {"mem_available_kib": 2801632, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45408256, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2801632}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:44.334653+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3138725}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:44.442367+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3148933}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 10208}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 1}
{"event": "sample", "pid": 1200, "sample": 3, "started_utc": "2026-12-28T07:04:44.444733+00:00", "ended_utc": "2026-12-28T07:04:44.570045+00:00", "wall_ms": 125.242687, "success": true, "usage_before": {"user_ms": 550.678, "system_ms": 236.958, "minor_faults": 36110, "major_faults": 0, "voluntary_context_switches": 614, "involuntary_context_switches": 101, "peak_rss_kib": 88192}, "usage_after": {"user_ms": 739.7139999999999, "system_ms": 312.83, "minor_faults": 52495, "major_faults": 0, "voluntary_context_switches": 638, "involuntary_context_switches": 152, "peak_rss_kib": 88192}, "usage_delta": {"user_ms": 189.03599999999994, "system_ms": 75.87199999999999, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 24, "involuntary_context_switches": 51, "peak_rss_kib": 0}, "rss_before_kib": 22492, "rss_after_kib": 22652, "memory_before": {"mem_available_kib": 2801380, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45412352, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2801380}, "memory_after": {"mem_available_kib": 2786500, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45051904, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2786500}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:44.444426+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3148933}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:44.570324+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3160442}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 11509}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 1}
{"event": "sample", "pid": 1200, "sample": 4, "started_utc": "2026-12-28T07:04:44.571623+00:00", "ended_utc": "2026-12-28T07:04:44.683408+00:00", "wall_ms": 111.729535, "success": true, "usage_before": {"user_ms": 740.853, "system_ms": 313.31199999999995, "minor_faults": 52496, "major_faults": 0, "voluntary_context_switches": 638, "involuntary_context_switches": 152, "peak_rss_kib": 88192}, "usage_after": {"user_ms": 931.13, "system_ms": 373.09, "minor_faults": 68881, "major_faults": 0, "voluntary_context_switches": 659, "involuntary_context_switches": 205, "peak_rss_kib": 88192}, "usage_delta": {"user_ms": 190.27700000000004, "system_ms": 59.77800000000002, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 21, "involuntary_context_switches": 53, "peak_rss_kib": 0}, "rss_before_kib": 22652, "rss_after_kib": 22600, "memory_before": {"mem_available_kib": 2786500, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45314048, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2786500}, "memory_after": {"mem_available_kib": 2785492, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45355008, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2785492}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:44.571469+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3160442}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:44.683710+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3169687}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 9245}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 1}
{"event": "sample", "pid": 1200, "sample": 5, "started_utc": "2026-12-28T07:04:44.687378+00:00", "ended_utc": "2026-12-28T07:04:44.794331+00:00", "wall_ms": 106.876496, "success": true, "usage_before": {"user_ms": 934.929, "system_ms": 373.33299999999997, "minor_faults": 68881, "major_faults": 0, "voluntary_context_switches": 659, "involuntary_context_switches": 205, "peak_rss_kib": 88192}, "usage_after": {"user_ms": 1135.9379999999999, "system_ms": 417.66999999999996, "minor_faults": 85266, "major_faults": 0, "voluntary_context_switches": 683, "involuntary_context_switches": 237, "peak_rss_kib": 88264}, "usage_delta": {"user_ms": 201.0089999999999, "system_ms": 44.33699999999999, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 24, "involuntary_context_switches": 32, "peak_rss_kib": 72}, "rss_before_kib": 22600, "rss_after_kib": 22740, "memory_before": {"mem_available_kib": 2785492, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45355008, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2785492}, "memory_after": {"mem_available_kib": 2783116, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45350912, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2783116}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:44.686773+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3169687}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:44.794552+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 4.89, "avg60": 2.07, "avg300": 0.76, "total": 3179409}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.64501953125, 0.9912109375, 0.36865234375]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 9722}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 1}
{"event": "worker_end", "timestamp_utc": "2026-12-28T07:04:44.796030+00:00", "pid": 1200, "usage": {"user_ms": 1137.2199999999998, "system_ms": 418.14199999999994, "minor_faults": 85266, "major_faults": 0, "voluntary_context_switches": 683, "involuntary_context_switches": 237, "peak_rss_kib": 88264}, "series": 1}
{"event": "launch", "series": 2, "timestamp_utc": "2026-12-28T07:04:54.860190+00:00", "gap_after_previous_exit_ms": 10031.565398, "process_check": {"timestamp_utc": "2026-12-28T07:04:54.856506+00:00", "competing_candidates": [], "scope": "visible /proc command lines; ancestor launchers excluded"}}
{"event": "worker_start", "timestamp_utc": "2026-12-28T07:04:55.264948+00:00", "pid": 1605, "baseline_rss_kib": 22656, "baseline_usage": {"user_ms": 114.329, "system_ms": 81.663, "minor_faults": 3310, "major_faults": 0, "voluntary_context_switches": 562, "involuntary_context_switches": 7, "peak_rss_kib": 22656}, "series": 2}
{"event": "sample", "pid": 1605, "sample": 1, "started_utc": "2026-12-28T07:04:55.266561+00:00", "ended_utc": "2026-12-28T07:04:55.418005+00:00", "wall_ms": 151.386498, "success": true, "usage_before": {"user_ms": 115.886, "system_ms": 81.663, "minor_faults": 3311, "major_faults": 0, "voluntary_context_switches": 562, "involuntary_context_switches": 7, "peak_rss_kib": 22656}, "usage_after": {"user_ms": 373.395, "system_ms": 244.277, "minor_faults": 19723, "major_faults": 0, "voluntary_context_switches": 590, "involuntary_context_switches": 67, "peak_rss_kib": 88576}, "usage_delta": {"user_ms": 257.509, "system_ms": 162.61399999999998, "minor_faults": 16412, "major_faults": 0, "voluntary_context_switches": 28, "involuntary_context_switches": 60, "peak_rss_kib": 65920}, "rss_before_kib": 22656, "rss_after_kib": 23044, "memory_before": {"mem_available_kib": 2728932, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 44818432, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2728932}, "memory_after": {"mem_available_kib": 2723192, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45510656, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2723192}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:55.266174+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3800409}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.833984375, 1.08935546875, 0.40771484375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:55.418229+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3811124}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.833984375, 1.08935546875, 0.40771484375]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 10715}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 2}
{"event": "sample", "pid": 1605, "sample": 2, "started_utc": "2026-12-28T07:04:55.420435+00:00", "ended_utc": "2026-12-28T07:04:55.539566+00:00", "wall_ms": 119.075016, "success": true, "usage_before": {"user_ms": 374.895, "system_ms": 245.25799999999998, "minor_faults": 19724, "major_faults": 0, "voluntary_context_switches": 590, "involuntary_context_switches": 67, "peak_rss_kib": 88576}, "usage_after": {"user_ms": 552.66, "system_ms": 321.006, "minor_faults": 36109, "major_faults": 0, "voluntary_context_switches": 614, "involuntary_context_switches": 96, "peak_rss_kib": 88576}, "usage_delta": {"user_ms": 177.765, "system_ms": 75.74799999999999, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 24, "involuntary_context_switches": 29, "peak_rss_kib": 0}, "rss_before_kib": 23044, "rss_after_kib": 22744, "memory_before": {"mem_available_kib": 2723332, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45510656, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2723332}, "memory_after": {"mem_available_kib": 2727564, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45707264, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2727564}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:55.420119+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3811124}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.833984375, 1.08935546875, 0.40771484375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:55.539808+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3822385}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.833984375, 1.08935546875, 0.40771484375]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 11261}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 2}
{"event": "sample", "pid": 1605, "sample": 3, "started_utc": "2026-12-28T07:04:55.541095+00:00", "ended_utc": "2026-12-28T07:04:55.668447+00:00", "wall_ms": 127.304511, "success": true, "usage_before": {"user_ms": 553.648, "system_ms": 321.58, "minor_faults": 36112, "major_faults": 0, "voluntary_context_switches": 614, "involuntary_context_switches": 96, "peak_rss_kib": 88576}, "usage_after": {"user_ms": 741.518, "system_ms": 409.786, "minor_faults": 52497, "major_faults": 0, "voluntary_context_switches": 641, "involuntary_context_switches": 174, "peak_rss_kib": 88576}, "usage_delta": {"user_ms": 187.87, "system_ms": 88.20600000000002, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 27, "involuntary_context_switches": 78, "peak_rss_kib": 0}, "rss_before_kib": 22744, "rss_after_kib": 22832, "memory_before": {"mem_available_kib": 2727508, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45707264, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2727508}, "memory_after": {"mem_available_kib": 2721208, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45707264, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2721208}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:55.540964+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3822385}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.833984375, 1.08935546875, 0.40771484375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:55.669059+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3832835}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.833984375, 1.08935546875, 0.40771484375]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 10450}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 2}
{"event": "sample", "pid": 1605, "sample": 4, "started_utc": "2026-12-28T07:04:55.671602+00:00", "ended_utc": "2026-12-28T07:04:55.815782+00:00", "wall_ms": 144.129786, "success": true, "usage_before": {"user_ms": 744.632, "system_ms": 409.786, "minor_faults": 52498, "major_faults": 0, "voluntary_context_switches": 641, "involuntary_context_switches": 175, "peak_rss_kib": 88576}, "usage_after": {"user_ms": 992.4689999999999, "system_ms": 493.033, "minor_faults": 68883, "major_faults": 0, "voluntary_context_switches": 668, "involuntary_context_switches": 196, "peak_rss_kib": 88576}, "usage_delta": {"user_ms": 247.837, "system_ms": 83.24700000000001, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 27, "involuntary_context_switches": 21, "peak_rss_kib": 0}, "rss_before_kib": 22832, "rss_after_kib": 22700, "memory_before": {"mem_available_kib": 2721304, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45707264, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2721304}, "memory_after": {"mem_available_kib": 2728384, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45240320, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2728384}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:55.671346+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3832835}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.833984375, 1.08935546875, 0.40771484375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:55.816114+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3840202}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.833984375, 1.08935546875, 0.40771484375]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 7367}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 2}
{"event": "sample", "pid": 1605, "sample": 5, "started_utc": "2026-12-28T07:04:55.818713+00:00", "ended_utc": "2026-12-28T07:04:55.946814+00:00", "wall_ms": 128.046651, "success": true, "usage_before": {"user_ms": 995.456, "system_ms": 493.033, "minor_faults": 68883, "major_faults": 0, "voluntary_context_switches": 668, "involuntary_context_switches": 196, "peak_rss_kib": 88576}, "usage_after": {"user_ms": 1197.5240000000001, "system_ms": 608.368, "minor_faults": 85268, "major_faults": 0, "voluntary_context_switches": 696, "involuntary_context_switches": 277, "peak_rss_kib": 88576}, "usage_delta": {"user_ms": 202.0680000000001, "system_ms": 115.33500000000004, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 28, "involuntary_context_switches": 81, "peak_rss_kib": 0}, "rss_before_kib": 22700, "rss_after_kib": 22584, "memory_before": {"mem_available_kib": 2728372, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45502464, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2728372}, "memory_after": {"mem_available_kib": 2726976, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45436928, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2726976}, "pressure_before": {"timestamp_utc": "2026-12-28T07:04:55.818294+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3840202}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [2.833984375, 1.08935546875, 0.40771484375]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:04:55.946997+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 5.17, "avg60": 2.66, "avg300": 0.93, "total": 3850527}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.087890625, 1.1708984375, 0.43798828125]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 10325}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 2}
{"event": "worker_end", "timestamp_utc": "2026-12-28T07:04:55.947639+00:00", "pid": 1605, "usage": {"user_ms": 1198.093, "system_ms": 608.657, "minor_faults": 85268, "major_faults": 0, "voluntary_context_switches": 696, "involuntary_context_switches": 277, "peak_rss_kib": 88576}, "series": 2}
{"event": "launch", "series": 3, "timestamp_utc": "2026-12-28T07:05:06.064968+00:00", "gap_after_previous_exit_ms": 10092.155043, "process_check": {"timestamp_utc": "2026-12-28T07:05:06.059288+00:00", "competing_candidates": [], "scope": "visible /proc command lines; ancestor launchers excluded"}}
{"event": "worker_start", "timestamp_utc": "2026-12-28T07:05:12.831921+00:00", "pid": 1948, "baseline_rss_kib": 22272, "baseline_usage": {"user_ms": 1230.2740000000001, "system_ms": 644.177, "minor_faults": 3311, "major_faults": 0, "voluntary_context_switches": 563, "involuntary_context_switches": 35, "peak_rss_kib": 22272}, "series": 3}
{"event": "sample", "pid": 1948, "sample": 1, "started_utc": "2026-12-28T07:05:12.834122+00:00", "ended_utc": "2026-12-28T07:05:13.107354+00:00", "wall_ms": 273.074086, "success": true, "usage_before": {"user_ms": 1232.509, "system_ms": 644.177, "minor_faults": 3312, "major_faults": 0, "voluntary_context_switches": 563, "involuntary_context_switches": 35, "peak_rss_kib": 22272}, "usage_after": {"user_ms": 1610.7469999999998, "system_ms": 1013.8229999999999, "minor_faults": 19723, "major_faults": 0, "voluntary_context_switches": 589, "involuntary_context_switches": 97, "peak_rss_kib": 87936}, "usage_delta": {"user_ms": 378.23799999999983, "system_ms": 369.64599999999984, "minor_faults": 16411, "major_faults": 0, "voluntary_context_switches": 26, "involuntary_context_switches": 62, "peak_rss_kib": 65664}, "rss_before_kib": 22272, "rss_after_kib": 22468, "memory_before": {"mem_available_kib": 2660884, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 44834816, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2660884}, "memory_after": {"mem_available_kib": 2663128, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 46063616, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2663128}, "pressure_before": {"timestamp_utc": "2026-12-28T07:05:12.833318+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4407106}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:05:13.107680+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4424582}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 17476}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 3}
{"event": "sample", "pid": 1948, "sample": 2, "started_utc": "2026-12-28T07:05:13.109604+00:00", "ended_utc": "2026-12-28T07:05:13.233273+00:00", "wall_ms": 123.450251, "success": true, "usage_before": {"user_ms": 1612.974, "system_ms": 1013.8229999999999, "minor_faults": 19725, "major_faults": 0, "voluntary_context_switches": 589, "involuntary_context_switches": 98, "peak_rss_kib": 87936}, "usage_after": {"user_ms": 1897.988, "system_ms": 1045.463, "minor_faults": 36110, "major_faults": 0, "voluntary_context_switches": 613, "involuntary_context_switches": 164, "peak_rss_kib": 88132}, "usage_delta": {"user_ms": 285.0140000000001, "system_ms": 31.6400000000001, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 24, "involuntary_context_switches": 66, "peak_rss_kib": 196}, "rss_before_kib": 22468, "rss_after_kib": 22648, "memory_before": {"mem_available_kib": 2663128, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 46063616, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2663128}, "memory_after": {"mem_available_kib": 2663016, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45604864, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2663016}, "pressure_before": {"timestamp_utc": "2026-12-28T07:05:13.109179+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4424582}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:05:13.234069+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4434264}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 9682}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 3}
{"event": "sample", "pid": 1948, "sample": 3, "started_utc": "2026-12-28T07:05:13.236319+00:00", "ended_utc": "2026-12-28T07:05:13.370421+00:00", "wall_ms": 134.047003, "success": true, "usage_before": {"user_ms": 1901.136, "system_ms": 1045.463, "minor_faults": 36112, "major_faults": 0, "voluntary_context_switches": 613, "involuntary_context_switches": 165, "peak_rss_kib": 88132}, "usage_after": {"user_ms": 2148.832, "system_ms": 1098.0049999999999, "minor_faults": 52497, "major_faults": 0, "voluntary_context_switches": 638, "involuntary_context_switches": 212, "peak_rss_kib": 88184}, "usage_delta": {"user_ms": 247.6959999999999, "system_ms": 52.541999999999916, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 25, "involuntary_context_switches": 47, "peak_rss_kib": 52}, "rss_before_kib": 22648, "rss_after_kib": 22676, "memory_before": {"mem_available_kib": 2663016, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 45604864, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2663016}, "memory_after": {"mem_available_kib": 2662612, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 46080000, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2662612}, "pressure_before": {"timestamp_utc": "2026-12-28T07:05:13.236056+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4434264}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:05:13.370689+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4443335}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 9071}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 3}
{"event": "sample", "pid": 1948, "sample": 4, "started_utc": "2026-12-28T07:05:13.373644+00:00", "ended_utc": "2026-12-28T07:05:13.487478+00:00", "wall_ms": 113.781651, "success": true, "usage_before": {"user_ms": 2152.107, "system_ms": 1098.0049999999999, "minor_faults": 52498, "major_faults": 0, "voluntary_context_switches": 638, "involuntary_context_switches": 212, "peak_rss_kib": 88184}, "usage_after": {"user_ms": 2365.942, "system_ms": 1124.86, "minor_faults": 68883, "major_faults": 0, "voluntary_context_switches": 663, "involuntary_context_switches": 292, "peak_rss_kib": 88212}, "usage_delta": {"user_ms": 213.83500000000004, "system_ms": 26.855000000000018, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 25, "involuntary_context_switches": 80, "peak_rss_kib": 28}, "rss_before_kib": 22676, "rss_after_kib": 22692, "memory_before": {"mem_available_kib": 2662612, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 46080000, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2662612}, "memory_after": {"mem_available_kib": 2660260, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 46333952, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2660260}, "pressure_before": {"timestamp_utc": "2026-12-28T07:05:13.373162+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4443335}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:05:13.487659+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4450145}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 6810}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 3}
{"event": "sample", "pid": 1948, "sample": 5, "started_utc": "2026-12-28T07:05:13.488796+00:00", "ended_utc": "2026-12-28T07:05:13.632805+00:00", "wall_ms": 143.952625, "success": true, "usage_before": {"user_ms": 2366.854, "system_ms": 1125.2930000000001, "minor_faults": 68883, "major_faults": 0, "voluntary_context_switches": 663, "involuntary_context_switches": 292, "peak_rss_kib": 88212}, "usage_after": {"user_ms": 2647.98, "system_ms": 1164.302, "minor_faults": 85268, "major_faults": 0, "voluntary_context_switches": 686, "involuntary_context_switches": 341, "peak_rss_kib": 88212}, "usage_delta": {"user_ms": 281.1260000000002, "system_ms": 39.00899999999979, "minor_faults": 16385, "major_faults": 0, "voluntary_context_switches": 23, "involuntary_context_switches": 49, "peak_rss_kib": 0}, "rss_before_kib": 22692, "rss_after_kib": 22620, "memory_before": {"mem_available_kib": 2660260, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 46333952, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2660260}, "memory_after": {"mem_available_kib": 2658728, "visible_cgroup_limits": [{"path": "/sys/fs/cgroup/init.scope", "limit_bytes": "max", "current_bytes": 46116864, "headroom_kib": null}], "visible_cgroup_headroom_kib": null, "cgroup_status": "no finite limit visible; hidden ancestors unknown", "effective_headroom_kib": 2658728}, "pressure_before": {"timestamp_utc": "2026-12-28T07:05:13.488661+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4450145}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_after": {"timestamp_utc": "2026-12-28T07:05:13.633580+00:00", "steal_ticks": 0, "clock_ticks_per_second": 100, "cpu_psi": {"status": "available", "rows": {"some": {"avg10": 3.22, "avg60": 2.69, "avg300": 1.05, "total": 4458669}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "memory_psi": {"status": "available", "rows": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "load_average": [3.0810546875, 1.26171875, 0.47998046875]}, "pressure_delta": {"steal_ticks": 0, "cpu_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 8524}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}, "memory_psi": {"some": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}, "full": {"avg10": 0.0, "avg60": 0.0, "avg300": 0.0, "total": 0}}}, "series": 3}
{"event": "worker_end", "timestamp_utc": "2026-12-28T07:05:13.635646+00:00", "pid": 1948, "usage": {"user_ms": 2647.98, "system_ms": 1167.224, "minor_faults": 85268, "major_faults": 0, "voluntary_context_switches": 686, "involuntary_context_switches": 341, "peak_rss_kib": 88212}, "series": 3}
{"event": "experiment_end", "timestamp_utc": "2026-12-28T07:05:13.723283+00:00", "samples": 15}
```

**VERIFIED — seluruh 15 sampel.**

| Proses | Sampel | Wall ms | User ms | System ms | Minor/major faults | Voluntary/involuntary switches | Peak RSS KiB |
|---|---|---:|---:|---:|---|---|---:|
| 1 | 1 | 128.393 | 203.455 | 121.113 | 16411/0 | 25/27 | 88192 |
| 1 | 2 | 106.725 | 177.783 | 66.854 | 16385/0 | 27/52 | 88192 |
| 1 | 3 | 125.243 | 189.036 | 75.872 | 16385/0 | 24/51 | 88192 |
| 1 | 4 | 111.730 | 190.277 | 59.778 | 16385/0 | 21/53 | 88192 |
| 1 | 5 | 106.876 | 201.009 | 44.337 | 16385/0 | 24/32 | 88264 |
| 2 | 1 | 151.386 | 257.509 | 162.614 | 16412/0 | 28/60 | 88576 |
| 2 | 2 | 119.075 | 177.765 | 75.748 | 16385/0 | 24/29 | 88576 |
| 2 | 3 | 127.305 | 187.870 | 88.206 | 16385/0 | 27/78 | 88576 |
| 2 | 4 | 144.130 | 247.837 | 83.247 | 16385/0 | 27/21 | 88576 |
| 2 | 5 | 128.047 | 202.068 | 115.335 | 16385/0 | 28/81 | 88576 |
| 3 | 1 | 273.074 | 378.238 | 369.646 | 16411/0 | 26/62 | 87936 |
| 3 | 2 | 123.450 | 285.014 | 31.640 | 16385/0 | 24/66 | 88132 |
| 3 | 3 | 134.047 | 247.696 | 52.542 | 16385/0 | 25/47 | 88184 |
| 3 | 4 | 113.782 | 213.835 | 26.855 | 16385/0 | 25/80 | 88212 |
| 3 | 5 | 143.953 | 281.126 | 39.009 | 16385/0 | 23/49 | 88212 |

| Proses | Pertama ms | Median ms | Min ms | Maks ms | Rentang 2–5 ms |
|---|---:|---:|---:|---:|---|
| 1 | 128.393 | 111.730 | 106.725 | 128.393 | 106.725–125.243 |
| 2 | 151.386 | 128.047 | 119.075 | 151.386 | 119.075–144.130 |
| 3 | 273.074 | 134.047 | 113.782 | 273.074 | 113.782–143.953 |

**UNKNOWN — batas pengukuran.** Tidak ada p95/p99 yang andal dari 15 sampel. CPU menjumlah thread dan dapat melebihi wall. ru_maxrss adalah puncak kumulatif proses, termasuk interpreter/pustaka; delta peak bukan alokasi per operasi. Worker tidak pernah hash, tetapi bukan cold-cache host/library. PSI/steal bersifat global WSL, tidak dapat diatribusikan kepada worker. Snapshot tekanan/memori mengapit pengukuran dan mencakup overhead observasi. getrusage mencakup overhead kecil wrapper pengukuran; wall hanya panggilan verify. Beban Windows, clock CPU, dan batas cgroup tersembunyi tidak diketahui. Memori bisa berubah di antara snapshot; tidak ada jaminan keselamatan absolut.

### E1 — interpretasi, perbandingan, dan audit eksekusi

**VERIFIED.** Eksekusi E1 selesai satu kali pada 2026-12-28 UTC: generator PID 1097, worker PID 1200/1605/1948, 15/15 verifikasi sukses. Interval terukur dari coordinator mendeteksi exit hingga launch berikutnya adalah 10031.565398 dan 10092.155043 ms (permintaan jeda 10 detik ditambah overhead observasi). Tidak ada warmup, retry, proses verifikasi keempat, ataupun verifikasi negatif. Scan kandidat benchmark pada `/proc` sebelum eksperimen dan sebelum setiap launch kosong. Scan berbasis command line tidak membuktikan ketiadaan semua beban lain atau program benchmark bernama berbeda.

**VERIFIED.** Baseline VmRSS worker berturut-turut 22528, 22656, 22272 KiB; peak akhir 88264, 88576, 88212 KiB. Baseline ru_maxrss sama dengan VmRSS tersebut, sehingga tidak membawa peak hashing generator. Snapshot MemAvailable sepanjang 15 operasi berada pada 2658728–2812884 KiB, melampaui guard 131072 KiB. `memory.max` yang terlihat bernilai `max`; headroom cgroup finite tidak tersedia karena tidak ada limit finite yang terlihat, bukan karena pengukuran gagal. Headroom efektif menggunakan MemAvailable dan batas finite yang terlihat bila ada. Batas ancestor tersembunyi tetap UNKNOWN.

**VERIFIED.** Semua delta major faults 0. Operasi pertama mencatat 16411/16412/16411 minor faults, berikutnya masing-masing 16385. Semua delta steal 0 tick; memory PSI `some`/`full` total dan delta 0; CPU PSI `some` delta 6810–17476 mikrodetik per interval, `full` delta 0. Nilai nol yang dilaporkan WSL bukan bukti bahwa host Windows bebas contention. CPU PSI global tidak mengisolasi worker atau membuktikan penyebab latensi.

| Dataset lokal | Pertama per proses (ms) | Median per proses (ms) | Maksimum (ms) |
|---|---|---|---:|
| Historis awal, hashing di proses yang sama | 5629.982 | 119.674 | 5629.982 |
| Historis tiga proses, hashing di proses yang sama | 134.646 / 87.950 / 99.464 | 744.246 / 87.950 / 90.764 | 1259.596 |
| E1, generator terpisah | 128.393 / 151.386 / 273.074 | 111.730 / 128.047 / 134.047 | 273.074 |

**INFERENCE.** Lonjakan historis 5629.982 ms tidak terulang di E1. Berbeda dari seri historis tiga proses, operasi pertama kini paling lambat di ketiga worker; selisih pertama terhadap maksimum sampel 2–5 masing-masing sekitar 3.150, 7.257, dan 129.121 ms. Ini pengamatan kecil, bukan bukti penalti first-call yang selalu terjadi. Metode hashing berubah, waktu eksekusi/beban host berbeda, dan tidak ada kontrol beban, sehingga tidak sah menyimpulkan perbaikan kausal dari perbandingan historis.

**VERIFIED.** Launch seri 3 tercatat 07:05:06.064968 UTC, sedangkan worker_start 07:05:12.831921 UTC: selang sekitar 6766.953 ms sebelum sampel pertama, di luar timer verify. Seri 1/2 memiliki selang sekitar 429.938/404.758 ms. CPU kumulatif baseline seri 3 juga lebih besar (user 1230.274 ms, system 644.177 ms). Selang launch-to-worker_start mencakup startup interpreter, impor, penjadwalan, pembacaan pipe, dan setup; bukan latensi verify.

**HYPOTHESIS.** Inisialisasi pertama pustaka/alokasi atau kondisi penjadwalan host dapat berkontribusi pada variasi first-call dan startup. Data tidak memisahkan penyebab ini. Minor faults yang mirip tidak cukup menjelaskan selisih latensi; global CPU PSI yang berubah tidak membuktikan hubungan kausal. Tidak dilakukan E2 untuk menguji hipotesis ini.

**UNKNOWN.** Efek cache sistem, CPU frequency, beban Windows, dan sumber startup seri 3 belum terukur langsung. Tidak ada kesimpulan p95/p99, keamanan kriptografis, parameter produksi, atau kapasitas login paralel. Target latensi, anggaran RAM produksi, dan implementasi T02 tetap di luar E1.

#### Perintah aktual dan batas otorisasi

**VERIFIED.** Semua perintah WSL dicoba dahulu melalui sandbox. Masing-masing ditolak dengan `Wsl/E_ACCESSDENIED` sebelum menjalankan interpreter; kemudian perintah WSL yang sama dijalankan melalui jalur izin elevated resmi. Tidak ada workaround namespace/process/container, instalasi, environment baru, layanan, atau perubahan Git. Working directory PowerShell adalah root repositori. Perintah dalam urutan eksekusi:

```powershell
# Pengecekan distro: sandbox ditolak, jalur izin resmi berhasil (Ubuntu).
wsl --list --quiet

# Preflight inline: sandbox ditolak; jalur izin resmi mencetak 3.12.3,
# kemudian NameError: name 'argon2' is not defined karena quoting lintas PowerShell/WSL.
# Tidak ada hash/verify yang dijalankan oleh perintah ini.
wsl -d Ubuntu --cd '/mnt/d/10 Proyek Cuan/01-dashboard-sosmed-marketing/dashboard-sosmed-vscode/benchmarks/argon2' -- .venv/bin/python -IB -c 'import sys,platform,importlib.metadata; print(platform.python_version()); print(importlib.metadata.version("argon2-cffi")); print(sys.prefix)'

# Setelah refaktor: sandbox ditolak; jalur izin resmi berhasil, exit 0.
wsl -d Ubuntu --cd '/mnt/d/10 Proyek Cuan/01-dashboard-sosmed-marketing/dashboard-sosmed-vscode/benchmarks/argon2' -- .venv/bin/python -IB benchmark.py --check

# Satu-satunya eksperimen: sandbox ditolak sebelum interpreter;
# jalur izin resmi berhasil, exit 0, 15/15 sampel seperti data mentah di atas.
wsl -d Ubuntu --cd '/mnt/d/10 Proyek Cuan/01-dashboard-sosmed-marketing/dashboard-sosmed-vscode/benchmarks/argon2' -- .venv/bin/python -IB benchmark.py

# Validasi diff dan cakupan (bukan menjalankan ulang eksperimen).
git diff --check
git diff --stat
git status --short
```

**VERIFIED — preflight 07:02:58 UTC.** Python 3.12.3, argon2-cffi 25.1.0, Ubuntu 24.04.5 LTS, kernel 6.6.87.2-microsoft-standard-WSL2, x86_64, 12 logical CPU dalam affinity. Profil Argon2id v19: memory 65536 KiB, time cost 3, parallelism 4, salt 16 byte, hash 32 byte. MemAvailable/effective headroom 2861020 KiB. CPU/memory PSI dan steal tersedia, kandidat proses pesaing kosong. Klaim runtime berasal dari preflight dan run baru, bukan disalin dari histori.

**VERIFIED — preservasi.** Sebelum tugas, kedua file benchmark sudah memiliki modifikasi lokal. Histori laporan tetap dipertahankan dan E1 ditambahkan di akhir; implementasi skrip disesuaikan dari versi lokal tersebut, bukan di-reset ke Git HEAD. Hanya `benchmarks/argon2/benchmark.py` dan `benchmarks/argon2/REPORT.md` dikerjakan. `git diff --check` sebelum eksperimen berhasil; peringatan Git hanya normalisasi LF/CRLF. Tidak menjalankan pytest/backend/DB karena tidak ada perubahan backend dan ruang lingkup hanya benchmark mandiri.

**VERIFIED — validasi akhir.** Setelah penambahan hasil dan audit, `git diff --check` exit 0; `git status --short` hanya mencantumkan dua file yang diotorisasi. Parsing JSONL memakai PowerShell `ConvertFrom-Json` memvalidasi tiga event worker_start, tepat 15 event sample sukses, dan lima sampel per seri. Tidak ada eksperimen ulang. Peringatan LF/CRLF tetap non-fatal.

### Koreksi audit pasca-run — kriteria penghentian tekanan memori

**VERIFIED — kekurangan implementasi.** Guard otomatis pada run E1 hanya memeriksa ambang headroom efektif 131072 KiB; memory PSI direkam sebagai observasi, tetapi tidak memicu penghentian otomatis bila tekanan memori naik secara tak terduga. Dengan demikian, persyaratan pengguna untuk penghentian pada eskalasi tekanan memori **belum dipenuhi sepenuhnya oleh implementasi**, dan tidak boleh dianggap seluruh kriteria keselamatan otomatis sudah terpenuhi. Semua snapshot memory PSI `some`/`full` dan deltanya pada run ini bernilai nol: tidak ada eskalasi yang teramati dalam jendela pengukuran, tetapi snapshot tidak membuktikan ketiadaan tekanan di luar jendela tersebut. Tidak dilakukan pengulangan eksperimen atau penetapan threshold produksi untuk menutup kekurangan ini.

**VERIFIED — perubahan kode pasca-run.** Audit menemukan counter steal yang absen sebelumnya akan menghentikan skrip, alih-alih ditandai tidak tersedia. Setelah run selesai, `pressure()` dan `pressure_delta()` diubah agar `/proc/stat` yang absen atau field steal yang tidak disediakan kernel menghasilkan `steal_ticks: null` dengan status `unavailable` eksplisit; data malformed/counter regresi tetap gagal. Data mentah E1 di atas berasal dari versi sebelum perubahan kecil ini, ketika steal tersedia dan seluruh delta nol; data tersebut tidak diubah. Validasi selanjutnya hanya sintaks, tanpa menjalankan ulang generator/worker.

**VERIFIED — asosiasi deskriptif CPU.** Sampel 3.1 memiliki wall terpanjang (273.074 ms) sekaligus user CPU tertinggi (378.238 ms) dan system CPU tertinggi (369.646 ms) di antara 15 sampel. Minor faults-nya 16411, mirip operasi pertama seri lain (16411/16412); major faults 0. Involuntary context switches-nya 62, bukan maksimum pengamatan (81 pada 2.5). Ini koinsidensi pengamatan yang terukur, bukan pengujian korelasi statistik ataupun bukti kausal. Akumulasi CPU lintas-thread tidak setara waktu wall; sumber kenaikan CPU/system tersebut masih UNKNOWN.

Perintah validasi sintaks pasca-review (sandbox ditolak `Wsl/E_ACCESSDENIED`, lalu memakai jalur izin resmi; hanya AST parse, tanpa impor/eksekusi kode benchmark):

```powershell
wsl -d Ubuntu --cd '/mnt/d/10 Proyek Cuan/01-dashboard-sosmed-marketing/dashboard-sosmed-vscode/benchmarks/argon2' -- .venv/bin/python -IB -c 'import ast,pathlib,sys; ast.parse(pathlib.Path(sys.argv[1]).read_text())' benchmark.py
```

**VERIFIED.** Validasi AST pasca-review selesai exit 0 tanpa output. Ini membuktikan sintaks dapat diparse, bukan uji runtime cabang unavailable. Tidak ada sampel benchmark tambahan.
