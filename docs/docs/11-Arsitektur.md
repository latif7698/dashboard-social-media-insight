# Arsitektur yang bisa dikelola sendiri

*Teknis  /  Rancangan implementasi*

**Gunakan satu aplikasi FastAPI dengan modul terpisah, PostgreSQL, dan antarmuka TypeScript + Vite. Jalankan secara lokal lewat Docker Compose. Mulai dari impor yang sederhana.**

## Aliran data

CSV atau API resmi masuk ke modul validasi. Tampilkan pratinjau, lalu simpan data dalam satu transaksi. Modul analitik membaca catatan yang valid. Modul aturan membuat tugas tinjauan. Pengiriman keluar tetap nonaktif di P0.


|Entitas|Isi dan aturan penting|
|---|---|
|accounts, contents|Pemilik, platform, ID eksternal, jenis, judul, waktu unggah. ID konten unik dalam satu akun.|
|metric_snapshots, audience_buckets|Sumber, cakupan, periode, waktu ambil, satuan, nilai dan status ketersediaan. Audiens hanya agregat.|
|comments, rules, review_tasks|ID komentar sumber, teks yang diperlukan, label, versi aturan, koreksi pengguna. Satu tugas aktif untuk satu komentar.|
|earning_items, earning_events, tracking_links|Item komisi, revisi, mata uang, tanggal, kode pelacakan dan bukti. Gunakan tipe angka desimal untuk uang.|
|imports, decisions, audit_events|Identitas berkas, hasil validasi, tindakan, alasan, tanggal tinjau dan catatan perubahan tanpa token atau isi sensitif.|

## Kontrak API internal yang diusulkan

POST /imports/preview memvalidasi berkas dan mengembalikan ID pratinjau milik pengguna. POST /imports/{id}/commit mengunci versi yang telah diperiksa. Tolak pratinjau kedaluwarsa.

GET /contents dan GET /contents/{id} menyajikan performa. GET /comments dan PATCH /tasks/{id} menangani tindak lanjut. GET /earnings merangkum kas. POST /decisions menyimpan keputusan.

> **Bila integrasi otomatis ditambahkan**  
> Gunakan antrean pekerjaan berbasis tabel dan proses pekerja terjadwal. Verifikasi webhook, simpan ID peristiwa unik, batasi percobaan ulang, dan periksa hasil kirim yang belum pasti. Tambah broker hanya jika volume menuntutnya.
