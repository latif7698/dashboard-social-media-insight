# BRD dan PRD v2

Pemilik akun ingin menentukan konten yang berkembang, mengenali audiens dan membaca pola pertanyaan tanpa berpindah laporan. Ukur waktu yang diperlukan untuk menemukan konten dengan pertumbuhan tayangan terbesar dan tiga topik komentar teratas. Target uji awal adalah selesai dalam lima menit dengan hasil sesuai data sumber.

## MVP

1. Pilih satu akun dan periode WIB. Tampilkan waktu data terakhir, status sumber dan perubahan tayangan. Bedakan periode pengukuran dari tanggal publikasi.
2. Urutkan konten menurut pertambahan tayangan. Buka detail untuk riwayat tayangan, jangkauan, suka, komentar, bagikan dan simpan. Jangan menjumlahkan jangkauan sebagai orang unik lintas konten.
3. Lihat distribusi negara, wilayah, usia dan gender per populasi serta periode resmi. Tampilkan hanya agregat yang diberikan. Jangan menyimpulkan karakteristik individu.
4. Cari komentar dan kelompokkan tema memakai kata utuh serta kamus bahasa Indonesia. Hitung ID unik per tema. Satu komentar bisa punya beberapa tema. Tampilkan contoh dan ukuran sampel. Tidak ada tindakan keluar.
5. Mulai dari CSV simulasi atau ekspor berizin. Kandidat konektor pertama Instagram Professional, bergantung akses. Tampilkan metrik yang tidak didukung sebagai tidak tersedia.

## Sesudah MVP

Instagram (akun Professional sebagai kandidat pertama), Facebook, YouTube, TikTok, Threads dan X/Twitter adalah kandidat. Shopee hanya dipertimbangkan untuk performa konten sosial yang diizinkan. Sebelum integrasi, verifikasi jenis akun, izin, definisi metrik, kuota dan retensi pada API resmi dengan akun uji berizin. Fixture menunjukkan kontrak internal, bukan bukti ketersediaan metrik platform.

Klasifikasi MVP menggunakan kamus deterministik. Pelatihan maupun inferensi ML/DL berada di luar MVP. Eksperimen mendatang dapat membandingkan aturan dengan TF-IDF dan regresi logistik di Google Colab memakai data berizin, pemisahan per konten dan waktu, macro-F1 serta analisis kesalahan per tema. Afiliasi, transaksi, pendapatan, pembuatan caption dan otomasi pemasaran berada di luar cakupan v2.
