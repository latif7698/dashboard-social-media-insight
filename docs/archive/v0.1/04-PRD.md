# Apa yang harus bisa dilakukan?

*PRD  /  Persyaratan fungsional*

**Jalur utama dimulai dari impor. Pengguna memilih satu konten, meninjau komentar, lalu membandingkan bukti penghasilan sebelum mencatat tindakan.**


|ID dan kebutuhan|Perilaku yang harus terlihat|Kriteria penerimaan|
|---|---|---|
|FR-01 • Akses pemilik|Pemilik masuk ke instalasi privat. Setiap permintaan memeriksa sesi dan kepemilikan data.|Akses tanpa sesi ditolak. Keluar membatalkan sesi. Pengujian ID milik pemilik lain ditolak.|
|FR-02 • Impor|Pilih jenis CSV, lihat pratinjau, jumlah baris baru dan pembaruan, lalu konfirmasi.|ID kosong atau referensi salah menunjukkan nomor baris. Kesalahan membatalkan satu berkas penuh. Impor ulang identik tidak menambah data.|
|FR-03 • Performa|Filter tanggal unggah dalam WIB, urutkan metrik, buka rincian dan lihat sumber.|Periode tidak mencampur tanggal unggah dan tanggal transaksi. Angka 0 berbeda dari data yang tidak tersedia.|
|FR-04 • Komentar|Pilih kategori, periksa teks, ubah label, simpan catatan dan status baru, ditinjau, atau selesai.|Komentar yang diedit dievaluasi ulang. Impor ulang tidak menghapus koreksi dan status pengguna.|
|FR-05 • Aturan|Pemilik mengatur frasa, pengecualian, prioritas dan templat jawaban. Tampilkan pratinjau hasil.|“LINK!” cocok dengan “link”. “Blink” tidak cocok. Dua aturan hanya membuat satu tugas aktif per komentar.|
|FR-06 • Penghasilan|Pilih periode transaksi, mata uang dan status. Buka bukti atribusi dari setiap baris.|Estimasi yang berubah menjadi cair hanya dihitung sekali. Transaksi tanpa bukti tetap terpisah.|
|FR-07 • Keputusan|Simpan tindakan, alasan, konten terkait, dan tanggal evaluasi. Tampilkan daftar tindakan terakhir.|Setelah muat ulang, keputusan masih terhubung dengan konten dan dapat ditandai selesai.|

## Kondisi saat data belum siap

Tampilkan contoh berlabel simulasi di lingkungan demo terpisah. Jika impor gagal, pertahankan hasil terakhir yang valid dan tunjukkan cara memperbaiki data. Ketika sumber terputus, tampilkan waktu sinkronisasi terakhir dan hentikan pekerjaan terjadwal.
