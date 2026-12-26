# Brief Antigravity dan Figcraft

Buat navigasi Ringkasan, Konten, Detail konten, Audiens, Komentar dan Sumber data. Sediakan login dan filter akun serta rentang WIB. Gunakan bahasa Indonesia. Rancang desktop 1440 dan mobile 390 piksel. Gunakan kontras terbaca, label grafik dan fokus keyboard. Jangan tampilkan metrik penjualan atau tombol balas.

| Komponen | Rute relatif akun | Field dan contoh simulasi |
|---|---|---|
| Perubahan tayangan | overview | views_delta +250, cakupan eligible_contents / total_contents 1/1 |
| Tren | contents/{content_id} | snapshots[].views, garis kumulatif, sediakan data awal untuk pembanding |
| Tabel | contents | title, reach 800, engagement_rate_pct 10 |
| Distribusi | audience | bucket ID, value 75, unit percent, population followers |
| Tema | comments | topic_counts, items[].body, tampilkan jumlah sampel |
| Status sumber | GET /accounts | last_sync_at, waktu terakhir berhasil |

Sediakan state loading, kosong, gagal, izin berakhir, data lama, nol dan tidak tersedia. Jangan mengubah null menjadi nol. Pisahkan contoh data dari hasil aktual. UI memakai angka dari API.

Serahkan tautan atau ID frame yang benar-benar dibuat, ekspor PNG bila tersedia, token warna dan tipografi, rincian komponen, aturan responsif, interaksi dan daftar field yang belum didukung. Simpan di design/ dan catat versi kontrak. Jangan menaruh kredensial atau komentar nyata di desain.
