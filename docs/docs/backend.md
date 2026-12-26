# Desain backend

Alur HTTP melewati router, validasi Pydantic, pemeriksaan kepemilikan, service, repository, lalu PostgreSQL. Pisahkan modul auth, accounts, ingestion, analytics, audience dan comments. Gunakan transaksi per berkas. Simpan waktu UTC, tampilkan WIB. Tambahkan indeks untuk foreign key dan filter waktu.

## Model relasional

| Tabel | Identitas dan relasi | Aturan |
|---|---|---|
| users | id UUID, email unik, password_hash | pemilik |
| sessions | token_hash, user_id FK, expires_at | dapat dicabut |
| accounts | id UUID, owner_id FK, platform, external_id | unik per pemilik dan platform untuk external_id |
| contents | id UUID, account_id FK, external_id, title, published_at | unik per akun dan external_id |
| snapshots | content_id FK, captured_at, views, reach, likes, comments_count, shares, saves | PK konten dan waktu, bigint nullable nonnegatif |
| comments | account_id, external_id, content_id, created_at, body, topics | unik per akun dan external_id, FK gabungan memastikan konten satu akun |
| audience | account_id FK, population, period_start, period_end, dimension, bucket, value, unit | unik semua dimensi termasuk periode dan unit, kecuali value |
| imports | id, account_id FK, kind, digest, status, imported_at | unik akun, jenis dan hash berkas sukses |

Tambahkan UNIQUE(account_id,id) pada contents untuk FK gabungan. Hubungkan baris impor ke imports. Koneksi API masa depan memakai penyimpanan rahasia terpisah.

## Logika pengukuran

Rentang [from,to) menggunakan waktu RFC3339. Untuk tiap konten pilih snapshot terakhir sebelum to dan snapshot terakhir sebelum from. Selisih views adalah nilai akhir dikurangi nilai awal. Jika salah satu hilang atau snapshot akhir lebih lama dari from, kembalikan null dan alasan. Pertahankan selisih negatif dengan penanda koreksi. Tampilkan kedua waktu pengukuran. Total perubahan hanya untuk konten dengan pasangan valid, sertakan cakupan. Tanpa pasangan valid hasil null.

Interaksi pada snapshot akhir = likes + comments_count + shares + saves jika semua ada dan sumber mengizinkan. ER = 100 × interaksi / reach. Pembagi nol atau komponen hilang menghasilkan null. Grafik memakai nilai kumulatif per waktu, jangan menjumlahkan snapshot.

## Ingestion

CSV internal di fixtures/ mencontohkan satu akun yang dipilih melalui URL. Impor metrics, comments lalu audience. Sel kosong berarti null. Validasi header, waktu, unit, kepemilikan dan referensi sebelum commit. Duplikat identik tidak mengubah data. Jika kunci sama dan nilai berbeda, tolak 409 dan minta tinjauan. Untuk konektor baca-saja nanti simpan cursor setelah transaksi berhasil, hormati Retry-After, batasi retry dan hentikan saat izin dicabut.
