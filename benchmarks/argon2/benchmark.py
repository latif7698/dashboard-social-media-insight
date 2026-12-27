"""Jalankan dari benchmarks/argon2 dengan .venv/bin/python -IB benchmark.py."""

import platform
import resource
import secrets
import sys
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from statistics import median
from time import perf_counter

from argon2 import PasswordHasher, Type, extract_parameters
from argon2.exceptions import VerifyMismatchError
from argon2.profiles import RFC_9106_LOW_MEMORY


def proc_kib(path, field):
    for line in Path(path).read_text().splitlines():
        if line.startswith(field + ":"):
            return int(line.split()[1])
    raise RuntimeError(f"{field} tidak ditemukan di {path}")


def main():
    if Path(sys.prefix) != Path(__file__).resolve().parent / ".venv":
        raise RuntimeError("Gunakan .venv khusus benchmark")
    profile = RFC_9106_LOW_MEMORY
    if profile.type != Type.ID:
        raise RuntimeError("Profil bukan Argon2id")

    available = proc_kib("/proc/meminfo", "MemAvailable")
    headroom = available
    root = Path("/sys/fs/cgroup")
    group = next(line[3:] for line in Path("/proc/self/cgroup").read_text().splitlines()
                 if line.startswith("0::"))
    directory = root / group.lstrip("/")
    while directory.is_relative_to(root):
        limit_file = directory / "memory.max"
        if limit_file.exists():
            limit = limit_file.read_text().strip()
            if limit != "max":
                used = int((directory / "memory.current").read_text())
                headroom = min(headroom, (int(limit) - used) // 1024)
        directory = directory.parent
    if headroom < 2 * profile.memory_cost:
        raise RuntimeError("Memori tersedia kurang dari dua kali memory_cost kandidat")

    hasher = PasswordHasher.from_parameters(profile)
    password = secrets.token_bytes(32)
    encoded = hasher.hash(password)
    actual = extract_parameters(encoded)
    if actual != profile:
        raise RuntimeError("Parameter hash berbeda dari profil")

    baseline = proc_kib("/proc/self/status", "VmRSS")
    setup_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    durations = []
    for _ in range(5):
        start = perf_counter()
        ok = hasher.verify(encoded, password)
        elapsed = (perf_counter() - start) * 1000
        if not ok:
            raise RuntimeError("Verifikasi positif gagal")
        durations.append(elapsed)

    wrong_password = password + b"x"
    start = perf_counter()
    try:
        hasher.verify(encoded, wrong_password)
    except VerifyMismatchError:
        mismatch_ms = (perf_counter() - start) * 1000
    else:
        raise RuntimeError("Sandi salah tidak menghasilkan VerifyMismatchError")
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    rows = "\n".join(f"| {i} | {ms:.3f} |" for i, ms in enumerate(durations, 1))
    print(f"""# Benchmark lokal Argon2id

**VERIFIED** — {datetime.now(timezone.utc).isoformat(timespec="seconds")}.

| Lingkungan dan parameter | Nilai |
|---|---|
| Sistem | {platform.freedesktop_os_release()['PRETTY_NAME']}, {platform.release()}, {platform.machine()} |
| Interpreter khusus benchmark | Python {platform.python_version()}, argon2-cffi {version('argon2-cffi')} |
| MemAvailable WSL sebelum setup | {available:,} KiB |
| Memori tersedia setelah memperhitungkan batas cgroup v2 yang terlihat | {headroom:,} KiB |
| Profil dan versi algoritme | RFC_9106_LOW_MEMORY, Argon2id v{actual.version} |
| Memory cost, time cost, parallelism | {actual.memory_cost} KiB, {actual.time_cost} iterasi, {actual.parallelism} lane |
| Salt dan panjang hash | {actual.salt_len} dan {actual.hash_len} byte |

**VERIFIED — metode.** Dari direktori benchmark, jalankan `.venv/bin/python -IB benchmark.py`.
Satu proses membuat satu sandi sintetis acak dan satu hash dengan
`PasswordHasher.from_parameters`. Parameter dibaca kembali dari hash.
Setelah setup, lima pemanggilan `verify` yang sukses diukur berurutan dengan
`time.perf_counter()`. Konkurensi permintaan tepat satu. Lane adalah parameter internal algoritme.

| Verifikasi sukses | Latensi (ms) |
|---|---:|
{rows}

**VERIFIED.** Median {median(durations):.3f} ms, minimum {min(durations):.3f} ms,
maksimum {max(durations):.3f} ms. Lima dari lima sukses. Satu pemeriksaan
negatif tambahan menghasilkan `VerifyMismatchError` dalam {mismatch_ms:.3f} ms,
di luar statistik lima sampel.

| RSS proses Linux | KiB |
|---|---:|
| Saat ini, sesudah hashing dan sebelum verifikasi pertama (VmRSS) | {baseline:,} |
| Puncak kumulatif hingga akhir setup (ru_maxrss) | {setup_peak:,} |
| Puncak kumulatif hingga pemeriksaan negatif selesai (ru_maxrss) | {peak:,} |

**UNKNOWN — keterbatasan.** RSS mencakup Python, pustaka native dan alokasi lain.
Puncak kumulatif dapat berasal dari hashing awal. VmRSS adalah cuplikan dari
/proc dan dapat bersifat perkiraan. Angka tersebut tidak mengisolasi memori
Argon2id. Lima sampel pada satu host dipengaruhi penjadwalan WSL dan beban
host. Latensi login ujung ke ujung dan kebutuhan memori untuk login paralel belum diukur.

**PROPOSED.** Ulangi seri serial pada beban host yang dicatat setelah pemilik
menetapkan target latensi dan anggaran RAM. Parameter produksi belum dipilih.""")


if __name__ == "__main__":
    main()
