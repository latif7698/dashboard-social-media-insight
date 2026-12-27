# Mengubah pola menjadi ide konten

*Analitik  /  Pengembangan model*

**Mulai dengan kategori yang memicu tindakan berbeda. Ukur kesalahan aturan sebelum memilih model yang lebih mahal.**

## Eksperimen klasifikasi komentar


|Tahap|Rancangan|Kapan dilanjutkan|
|---|---|---|
|Aturan awal|Kelompokkan harga, stok, tautan, keluhan, dan lainnya. Uji negasi, singkatan, emoji dan komentar campuran.|Tinjau kesalahan dan contoh yang tidak terdeteksi. Tambah label sentimen terpisah bila membantu bisnis.|
|ML klasik|Jika hak penggunaan jelas, labeli komentar secara manual. Bandingkan aturan dengan TF-IDF kata dan karakter + regresi logistik per label.|Pisahkan data uji menurut konten dan waktu. Hindari komentar duplikat lintas bagian. Bandingkan macro-F1 serta presisi dan recall tiap kelas.|
|Model bahasa|Uji model bahasa Indonesia untuk kasus ambigu. Bandingkan kualitas, latensi, dan biaya per 1.000 komentar.|Contoh ambang keputusan awal adalah kenaikan macro-F1 0,05 tanpa menurunkan presisi kategori penting. Tinjau sampel kecil secara manual.|

## Bentuk insight yang bisa diperiksa

Tampilkan jumlah, persentase, periode, pembanding, tautan ke contoh komentar dan saran tindakan. Misalnya, jika pertanyaan ukuran naik dari 6/60 menjadi 15/75, proporsinya naik dari 10% menjadi 20% atau 10 poin persentase. Uji video panduan ukuran dan cek ulang setelah tujuh hari.

## Asisten caption dan kata kunci

Gunakan brief, judul, deskripsi produk, dan transkrip milik pengguna. Ambil frasa penting, tunjukkan potongan teks asal, lalu buat dua draf dengan AIDA (perhatian, minat, keinginan, tindakan) dan PAS (masalah, dampak, solusi). Sarankan tagar topik, produk, dan audiens.

> **Contoh keluaran dari brief tas**  
> “Bingung pilih tas M atau L? Lihat perbandingan kapasitas keduanya sebelum memilih. Tulis UKURAN untuk meminta panduan.” Frasa “ukuran tas” dan #PanduanUkuran berasal dari isi konten. Volume pencarian dan tren memerlukan data tambahan.
