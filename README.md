# Social Media Insight Dashboard

Backend pemantauan media sosial. T01 menyediakan aplikasi FastAPI, PostgreSQL lokal dan baseline Alembic. Hanya endpoint health yang tersedia. Rute lain dalam kontrak masih direncanakan.

## Navigasi

- [Produk v2](docs/produk.md), [arsitektur dan skema](docs/backend.md), [kontrak API](docs/api.md), [keamanan](docs/security.md).
- [Tugas aktif](TASKS.md), [keputusan dan usulan](docs/DECISIONS.md), [aturan repositori](AGENTS.md).
- [Handoff desain](docs/design/HANDOFF.md), [fixture CSV v2](docs/fixtures/), [arsip v0.1 yang kedaluwarsa](docs/archive/v0.1/README.md).

## Menjalankan di WSL Ubuntu

Gunakan Bash, Python 3.12, uv, Docker Compose dan OpenSSL. Untuk menyiapkan dependensi sebagai pemilik proyek, jalankan dari direktori backend.

```bash
cd backend
uv sync --locked --group dev
source .venv/bin/activate
cd ..
```

Dari root proyek, buat `.env` lokal untuk setup pertama. Perintah berikut mengisi kata sandi acak hanya saat membuat file baru.

```bash
if [ ! -e .env ]; then
  (umask 077 && sed "s/^POSTGRES_PASSWORD=$/POSTGRES_PASSWORD=$(openssl rand -hex 24)/" .env.example > .env)
fi
set -a
source .env
set +a
docker compose up -d --wait db
```

Jalankan migrasi dengan kredensial migrator, lalu mulai API dari `backend/`. Contoh URL memakai kata sandi heksadesimal dari langkah sebelumnya.

```bash
cd backend
MIGRATION_DATABASE_URL="postgresql+psycopg://${POSTGRES_USER}:${POSTGRES_PASSWORD}@127.0.0.1:${POSTGRES_PORT}/${POSTGRES_DB}" python -m alembic upgrade head
unset POSTGRES_PASSWORD
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Dari terminal kedua, `curl -i http://127.0.0.1:8000/api/v1/health` menghasilkan HTTP 200 dengan `{"status":"ok"}`. Endpoint publik ini memeriksa proses API dan dapat berjalan tanpa koneksi database.

## Pengujian

Dari root proyek, gunakan project Compose khusus tes dengan volume terpisah dan port lokal yang dipilih Docker. Jalankan dalam subshell agar variabel tes berakhir bersama sesi tersebut.

```bash
(
  set -eu
  export COMPOSE_PROJECT_NAME="social-t01-test-$$"
  export POSTGRES_DB=social_monitor_test POSTGRES_USER=test_migrator POSTGRES_PORT=0
  export POSTGRES_PASSWORD="$(openssl rand -hex 24)"
  trap 'docker compose down --volumes' EXIT
  docker compose up -d --wait db
  endpoint=$(docker compose port db 5432)
  export TEST_DATABASE_URL="postgresql+psycopg://${POSTGRES_USER}:${POSTGRES_PASSWORD}@${endpoint}/${POSTGRES_DB}"
  (cd backend && uv run --no-sync python -m pytest -v && uv run --no-sync ruff check .)
)
```

Tes integrasi menjalankan migrasi hingga `head` dan membaca revisi dari PostgreSQL. Tanpa `TEST_DATABASE_URL`, pytest melewati tes tersebut. Nama database tes wajib berakhiran `_test`. Pada audit T01 dari `backend/`, `uv run --no-sync pytest -v` gagal mengimpor modul `main` saat koleksi. Pemanggilan modul Python di atas berhasil mengoleksi dan menjalankan kedua tes. Pemanggilan `python -m pytest -v` menambahkan direktori kerja ke jalur impor Python, sehingga tes dapat menemukan `backend/main.py` melalui `from main import app`. Perbaikan untuk pemanggilan `pytest -v` dapat ditinjau sebagai pekerjaan terpisah. Ruff memakai konfigurasi bawaan. [Dokumentasi pemanggilan pytest](https://docs.pytest.org/en/stable/how-to/usage.html#calling-pytest-through-python-m-pytest)

## Prompt untuk Antigravity

Baca docs/design/HANDOFF.md, docs/produk.md dan docs/api.md. Gunakan Figcraft jika koneksinya tersedia. Kerjakan hanya desain. Serahkan ID frame atau ekspor dan tabel pemetaan melalui docs/design/. Bila akses tidak tersedia, siapkan spesifikasi frame dan laporkan bahwa desain belum diterapkan.

## Referensi

- [Instruksi Codex](https://developers.openai.com/codex/guides/agents-md/)
- [Claude Code memory](https://code.claude.com/docs/en/memory)
- [OWASP REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html)
- [Instagram Media Insights](https://www.postman.com/meta/instagram/request/hsmnw86/media-insights)
