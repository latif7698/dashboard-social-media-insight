# Kontrak REST v1

Prefix /api/v1. Publikasikan OpenAPI dari skema FastAPI. JSON kecuali unggahan multipart. ID internal UUID. Gunakan sesi cookie. Semua rute akun memeriksa kepemilikan termasuk objek anak.

| Metode dan path | Input | Output sukses |
|---|---|---|
| GET /health | publik | 200 status |
| POST /session | email, password | 200 csrf_token dan cookie sesi |
| DELETE /session | X-CSRF-Token | 204 |
| GET /accounts | sesi | 200 items berisi id, platform, label, last_sync_at |
| POST /accounts/{id}/imports | kind metrics/comments/audience, file, X-CSRF-Token | 200 inserted, skipped |
| GET /accounts/{id}/overview | from, to | 200 sesuai contoh |
| GET /accounts/{id}/contents | from, to, cursor | 200 items berisi id, title, views_delta, reach, likes, comments_count, shares, saves, engagement_rate_pct, baseline_at, captured_at, reason |
| GET /accounts/{id}/contents/{content_id} | from, to | 200 title, snapshots urut waktu |
| GET /accounts/{id}/comments | from, to, q, topic, cursor | 200 items berisi id, body, created_at, topics dan topic_counts untuk keseluruhan filter |
| GET /accounts/{id}/audience | from, to, dimension, population | 200 items berisi bucket, value, unit untuk periode persis sama |

Daftar konten diurutkan views_delta menurun lalu id, null terakhir. Komentar terbaru dulu lalu id. Gunakan next_cursor nullable, 25 item per halaman. from dan to wajib untuk analitik, termasuk offset waktu. Encode tanda tambah dalam URL. Kesalahan memakai code, message, request_id dan row opsional. Gunakan 401 sesi, 403 CSRF, 404 objek, 409 konflik, 413 ukuran, 422 input, 429 batas.

Contoh overview untuk 2 Desember 2026 pukul 00.00 sampai 3 Desember 2026 pukul 00.00 WIB eksklusif, setelah impor simulasi.

```json
{"views_delta":250,"eligible_contents":1,"total_contents":1,"last_snapshot_at":"2026-12-02T23:00:00+07:00","reason":null}
```
