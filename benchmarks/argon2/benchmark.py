"""E1: .venv/bin/python -IB benchmark.py [--check]; no credential files."""

import json
import os
import platform
import resource
import secrets
import subprocess
import sys
import time
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from statistics import median

from argon2 import PasswordHasher, Type, extract_parameters
from argon2.profiles import RFC_9106_LOW_MEMORY

SCRIPT = Path(__file__).resolve()
PROFILE = RFC_9106_LOW_MEMORY


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def proc_kib(path, field):
    for line in Path(path).read_text().splitlines():
        if line.startswith(field + ":"):
            return int(line.split()[1])
    raise RuntimeError(f"Missing {field} in {path}")


def environment():
    if Path(sys.prefix).resolve() != (SCRIPT.parent / ".venv").resolve():
        raise RuntimeError("Use existing benchmark .venv")
    if platform.python_version() != "3.12.3" or version("argon2-cffi") != "25.1.0":
        raise RuntimeError("Runtime version mismatch")
    expected = (Type.ID, 19, 65536, 3, 4, 16, 32)
    actual = (PROFILE.type, PROFILE.version, PROFILE.memory_cost, PROFILE.time_cost,
              PROFILE.parallelism, PROFILE.salt_len, PROFILE.hash_len)
    if actual != expected:
        raise RuntimeError("RFC_9106_LOW_MEMORY mismatch")
    return {"python": platform.python_version(), "argon2_cffi": version("argon2-cffi"),
            "system": platform.freedesktop_os_release()["PRETTY_NAME"],
            "kernel": platform.release(), "architecture": platform.machine(),
            "prefix": sys.prefix, "affinity": sorted(os.sched_getaffinity(0)),
            "parameters": {"type": "Argon2id", "version": 19, "memory_kib": 65536,
                           "time_cost": 3, "parallelism": 4, "salt_len": 16, "hash_len": 32}}


def memory():
    available = proc_kib("/proc/meminfo", "MemAvailable")
    root = Path("/sys/fs/cgroup")
    group = next((line[3:] for line in Path("/proc/self/cgroup").read_text().splitlines()
                  if line.startswith("0::")), None)
    if group is None:
        raise RuntimeError("Cannot measure cgroup v2 headroom")
    directory = (root / group.lstrip("/")).resolve()
    if not directory.is_relative_to(root):
        raise RuntimeError("Cgroup path outside visible mount")
    limits = []
    while directory.is_relative_to(root):
        limit_file = directory / "memory.max"
        if limit_file.exists():
            limit = limit_file.read_text().strip()
            used = int((directory / "memory.current").read_text())
            limits.append({"path": str(directory), "limit_bytes": limit,
                           "current_bytes": used,
                           "headroom_kib": None if limit == "max" else (int(limit) - used) // 1024})
        directory = directory.parent
    if not (root / "cgroup.controllers").exists():
        raise RuntimeError("Cgroup v2 mount unavailable")
    finite = [x["headroom_kib"] for x in limits if x["headroom_kib"] is not None]
    headroom = min([available] + finite)
    return {"mem_available_kib": available, "visible_cgroup_limits": limits,
            "visible_cgroup_headroom_kib": min(finite) if finite else None,
            "cgroup_status": "finite" if finite else "no finite limit visible; hidden ancestors unknown",
            "effective_headroom_kib": headroom}


def safety(snapshot):
    # Conservative experiment guard, not a production sizing decision.
    if snapshot["effective_headroom_kib"] < 2 * PROFILE.memory_cost:
        raise RuntimeError("Unsafe memory: effective headroom below 131072 KiB")


def psi(kind):
    path = Path("/proc/pressure") / kind
    if not path.exists():
        return {"status": "unavailable", "reason": str(path) + " absent"}
    rows = {}
    for line in path.read_text().splitlines():
        parts = line.split()
        rows[parts[0]] = {key: int(value) if key == "total" else float(value)
                          for key, value in (item.split("=") for item in parts[1:])}
    if "some" not in rows:
        raise RuntimeError("Malformed PSI measurement")
    return {"status": "available", "rows": rows}


def pressure():
    steal_ticks = None
    steal_status = "unavailable: /proc/stat absent"
    path = Path("/proc/stat")
    if path.exists():
        values = path.read_text().splitlines()[0].split()
        if not values or values[0] != "cpu":
            raise RuntimeError("Malformed aggregate CPU measurement")
        if len(values) >= 9:
            steal_ticks = int(values[8])
            steal_status = "available"
        else:
            steal_status = "unavailable: kernel omits aggregate steal counter"
    return {"timestamp_utc": stamp(), "steal_ticks": steal_ticks,
            "steal_status": steal_status,
            "clock_ticks_per_second": os.sysconf("SC_CLK_TCK"),
            "cpu_psi": psi("cpu"), "memory_psi": psi("memory"),
            "load_average": os.getloadavg()}


def pressure_delta(before, after):
    if before["steal_ticks"] is None or after["steal_ticks"] is None:
        result = {"steal_ticks": None, "steal_status": "unavailable"}
    else:
        result = {"steal_ticks": after["steal_ticks"] - before["steal_ticks"],
                  "steal_status": "available"}
        if result["steal_ticks"] < 0:
            raise RuntimeError("Steal counter regressed")
    for key in ("cpu_psi", "memory_psi"):
        if before[key]["status"] != "available" or after[key]["status"] != "available":
            result[key] = {"status": "unavailable"}
            continue
        result[key] = {}
        for row, counters in before[key]["rows"].items():
            delta = {k: after[key]["rows"][row][k] - v for k, v in counters.items()}
            if delta["total"] < 0:
                raise RuntimeError("PSI counter regressed")
            result[key][row] = delta
    return result


def usage():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return {"user_ms": r.ru_utime * 1000, "system_ms": r.ru_stime * 1000,
            "minor_faults": r.ru_minflt, "major_faults": r.ru_majflt,
            "voluntary_context_switches": r.ru_nvcsw,
            "involuntary_context_switches": r.ru_nivcsw, "peak_rss_kib": r.ru_maxrss}


def competing():
    ignored = {os.getpid()}
    pid = os.getppid()
    while pid > 0 and pid not in ignored:
        ignored.add(pid)
        text = Path(f"/proc/{pid}/status").read_text()
        pid = int(next(x.split()[1] for x in text.splitlines() if x.startswith("PPid:")))
    found = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit() or int(entry.name) in ignored:
            continue
        try:
            command = (entry / "cmdline").read_bytes().replace(b"\0", b" ")
        except FileNotFoundError:
            continue
        if b"benchmark.py" in command or b"benchmarks/argon2" in command:
            found.append(int(entry.name))
    if found:
        raise RuntimeError(f"Competing benchmark candidates: {found}")
    return {"timestamp_utc": stamp(), "competing_candidates": found,
            "scope": "visible /proc command lines; ancestor launchers excluded"}


def emit(value):
    print(json.dumps(value, ensure_ascii=False), flush=True)


def worker():
    environment()
    payload = json.load(sys.stdin)
    encoded, password = payload["encoded"], bytes.fromhex(payload["password_hex"])
    if extract_parameters(encoded) != PROFILE:
        raise RuntimeError("Input hash parameters mismatch")
    hasher = PasswordHasher.from_parameters(PROFILE)
    baseline = proc_kib("/proc/self/status", "VmRSS")
    emit({"event": "worker_start", "timestamp_utc": stamp(), "pid": os.getpid(),
          "baseline_rss_kib": baseline, "baseline_usage": usage()})
    for index in range(1, 6):
        mem_before = memory()
        safety(mem_before)
        pressure_before = pressure()
        rss_before = proc_kib("/proc/self/status", "VmRSS")
        started = stamp()
        cpu_before = usage()
        start_ns = time.perf_counter_ns()
        ok = hasher.verify(encoded, password)
        end_ns = time.perf_counter_ns()
        cpu_after = usage()
        ended = stamp()
        pressure_after = pressure()
        mem_after = memory()
        row = {"event": "sample", "pid": os.getpid(), "sample": index,
               "started_utc": started, "ended_utc": ended,
               "wall_ms": (end_ns - start_ns) / 1e6, "success": bool(ok),
               "usage_before": cpu_before, "usage_after": cpu_after,
               "usage_delta": {key: cpu_after[key] - cpu_before[key] for key in cpu_before},
               "rss_before_kib": rss_before,
               "rss_after_kib": proc_kib("/proc/self/status", "VmRSS"),
               "memory_before": mem_before, "memory_after": mem_after,
               "pressure_before": pressure_before, "pressure_after": pressure_after,
               "pressure_delta": pressure_delta(pressure_before, pressure_after)}
        emit(row)
        if not ok:
            raise RuntimeError("Verification failed")
        safety(mem_after)
    emit({"event": "worker_end", "timestamp_utc": stamp(), "pid": os.getpid(), "usage": usage()})


def command(mode):
    return [sys.executable, "-IB", str(SCRIPT), mode]


def coordinator():
    env = environment()
    check = competing()
    before = memory()
    safety(before)
    # Hash generation is a separate process, avoiding inherited hashing RSS peaks.
    generated = subprocess.run(command("--generate"), text=True, capture_output=True, check=True)
    payload = json.loads(generated.stdout)
    report = SCRIPT.with_name("REPORT.md")
    samples = []
    with report.open("a", encoding="utf-8") as out:
        out.write("\n\n## E1 — verifikasi pada tiga proses baru, tanpa hashing lokal\n\n")
        out.write("**VERIFIED — metode.** Satu generator terpisah membuat sandi/hash sintetis; "
                  "hanya pipe stdin/stdout membawa pasangan yang sama ke tiga worker baru. "
                  "Setiap worker tepat lima verify, serial, tanpa warmup/pemeriksaan negatif. "
                  "Jeda eksperimen 10 detik setelah worker selesai sebelum worker berikutnya. "
                  "Tidak ada kredensial ditulis ke laporan/disk oleh skrip.\n\n")
        out.write("**VERIFIED — guard sebelum eksekusi.** Python 3.12.3, argon2-cffi 25.1.0, "
                  "profil RFC_9106_LOW_MEMORY diperiksa; headroom efektif minimal 131072 KiB "
                  "sebelum generator dan setiap verify, serta sesudah verify. Ini guard konservatif "
                  "eksperimen, bukan keputusan produksi. PSI hanya observasi, tanpa ambang buatan. "
                  "Gagal ukur/metode/verifikasi atau memori tidak aman menghentikan seri, tanpa retry.\n\n")
        out.write("Data mentah JSONL (waktu UTC; CPU/wall ms, RSS KiB; PSI total mikrodetik, "
                  "avg berupa persen; delta avg adalah selisih snapshot, bukan utilisasi interval):\n\n```jsonl\n")
        def record(event):
            out.write(json.dumps(event, ensure_ascii=False) + "\n")
            out.flush()
            emit(event)
        record({"event": "experiment_start", "timestamp_utc": stamp(), "environment": env,
                "process_check": check, "memory": before, "generator": payload["measurement"]})
        previous_end_ns = None
        try:
            for series in range(1, 4):
                if previous_end_ns is not None:
                    time.sleep(10)  # Scientific pacing, not a shell timer or task polling.
                check = competing()
                safety(memory())
                launch_ns = time.perf_counter_ns()
                record({"event": "launch", "series": series, "timestamp_utc": stamp(),
                        "gap_after_previous_exit_ms": None if previous_end_ns is None else
                        (launch_ns - previous_end_ns) / 1e6, "process_check": check})
                result = subprocess.run(command("--worker"), input=json.dumps(payload),
                                        text=True, capture_output=True)
                previous_end_ns = time.perf_counter_ns()
                for line in result.stdout.splitlines():
                    event = json.loads(line)
                    event["series"] = series
                    record(event)
                    if event["event"] == "sample":
                        samples.append(event)
                if result.returncode:
                    # Do not log arbitrary stderr, which could contain sensitive input.
                    raise RuntimeError(f"Worker {series} failed; exit {result.returncode}")
                if len([x for x in samples if x["series"] == series]) != 5:
                    raise RuntimeError("Unexpected sample count")
            record({"event": "experiment_end", "timestamp_utc": stamp(), "samples": len(samples)})
        except Exception as exc:
            record({"event": "STOPPED", "timestamp_utc": stamp(), "reason": str(exc),
                    "completed_samples": len(samples)})
            raise
        finally:
            out.write("```\n\n")
        out.write("**VERIFIED — seluruh 15 sampel.**\n\n"
                  "| Proses | Sampel | Wall ms | User ms | System ms | Minor/major faults | Voluntary/involuntary switches | Peak RSS KiB |\n"
                  "|---|---|---:|---:|---:|---|---|---:|\n")
        for row in samples:
            d = row["usage_delta"]
            out.write(f"| {row['series']} | {row['sample']} | {row['wall_ms']:.3f} | "
                      f"{d['user_ms']:.3f} | {d['system_ms']:.3f} | "
                      f"{d['minor_faults']}/{d['major_faults']} | "
                      f"{d['voluntary_context_switches']}/{d['involuntary_context_switches']} | "
                      f"{row['usage_after']['peak_rss_kib']} |\n")
        out.write("\n| Proses | Pertama ms | Median ms | Min ms | Maks ms | Rentang 2–5 ms |\n"
                  "|---|---:|---:|---:|---:|---|\n")
        for series in range(1, 4):
            values = [x["wall_ms"] for x in samples if x["series"] == series]
            out.write(f"| {series} | {values[0]:.3f} | {median(values):.3f} | "
                      f"{min(values):.3f} | {max(values):.3f} | "
                      f"{min(values[1:]):.3f}–{max(values[1:]):.3f} |\n")
        out.write("\n**UNKNOWN — batas pengukuran.** Tidak ada p95/p99 yang andal dari 15 sampel. "
                  "CPU menjumlah thread dan dapat melebihi wall. ru_maxrss adalah puncak kumulatif "
                  "proses, termasuk interpreter/pustaka; delta peak bukan alokasi per operasi. "
                  "Worker tidak pernah hash, tetapi bukan cold-cache host/library. "
                  "PSI/steal bersifat global WSL, tidak dapat diatribusikan kepada worker. "
                  "Snapshot tekanan/memori mengapit pengukuran dan mencakup overhead observasi. "
                  "getrusage mencakup overhead kecil wrapper pengukuran; wall hanya panggilan verify. "
                  "Beban Windows, clock CPU, dan batas cgroup tersembunyi tidak diketahui. "
                  "Memori bisa berubah di antara snapshot; tidak ada jaminan keselamatan absolut.\n")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--run"
    if mode == "--check":
        emit({"environment": environment(), "process_check": competing(), "memory": memory(),
              "pressure": pressure()})
        safety(memory())
    elif mode == "--generate":
        environment()
        safety(memory())
        password = secrets.token_bytes(32)
        start = stamp()
        tick = time.perf_counter_ns()
        encoded = PasswordHasher.from_parameters(PROFILE).hash(password)
        elapsed = (time.perf_counter_ns() - tick) / 1e6
        if extract_parameters(encoded) != PROFILE:
            raise RuntimeError("Generated parameters mismatch")
        emit({"encoded": encoded, "password_hex": password.hex(),
              "measurement": {"pid": os.getpid(), "started_utc": start,
                              "ended_utc": stamp(), "hash_ms": elapsed}})
    elif mode == "--worker":
        worker()
    elif mode == "--run":
        coordinator()
    else:
        raise RuntimeError("Unknown mode")


if __name__ == "__main__":
    main()
