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
