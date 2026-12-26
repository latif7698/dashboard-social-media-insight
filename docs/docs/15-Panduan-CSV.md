# Panduan data simulasi

Semua baris adalah rekaan. CSV ini adalah **kontrak internal usulan**, bukan ekspor resmi Instagram atau Shopee. Petakan kolom sumber sebelum mengimpor. Gunakan UTF-8, pemisah koma, baris pertama berisi nama kolom, tanggal ISO 8601, dan nominal tanpa tanda mata uang maupun pemisah ribuan. Sel kosong berarti nilai tidak tersedia.

## Urutan impor untuk demo

1. Masukkan `contoh/konten.csv`. Satu catatan untuk setiap kombinasi platform, akun, konten dan waktu pengambilan. Angka kumulatif tidak boleh negatif. Kode pelacakan contoh diasumsikan eksklusif per konten dalam satu instalasi. Pada integrasi nyata simpan juga sumber afiliasi, akun afiliasi dan masa berlaku kode pada tabel pemetaan.
2. Masukkan `contoh/komentar.csv`. Wajib ada referensi konten. Gunakan kunci platform + akun + ID komentar. Komentar hanya sampel. Cocokkan kata utuh link, harga, stok. Kecualikan “jangan kirim link”. Hasil yang diharapkan adalah C01, C02, C05, C06, C07.
3. Masukkan `contoh/komisi.csv`. Kunci item adalah source + affiliate_account + item_id. Revisi tertinggi berlaku. Abaikan baris identik dan versi usang. Tolak revisi sama dengan isi berbeda. Status utama estimated, validated, paid, cancelled. Tanggal paid_at wajib untuk paid. Untuk penyesuaian sesudah cair, buat baris baru berstatus adjustment dengan nominal bertanda dan kolom opsional original_item_id yang merujuk item paid. Tanggal paid_at menyatakan tanggal penyesuaian. Jangan hapus pembayaran asal.
4. Periksa kas 1–7 Desember 2026. Kas cair Rp70.000 terdiri dari A Rp15.000, B Rp45.000 dan tanpa atribusi Rp10.000. Rp20.000 masih estimasi. Impor tiga berkas itu sekali lagi dan pastikan tidak ada perubahan.
5. Uji pembaruan dengan `contoh/revisi-komisi.csv`. Perluas periode kas sampai 9 Desember. Kas total Rp90.000, konten B Rp65.000 dan estimasi tersisa nol. Kas 1–7 Desember harus tetap Rp70.000. Impor ulang versi awal tidak boleh membatalkan revisi.

## Catatan implementasi

- Pastikan setiap ID dibaca sebagai string agar angka nol di awal tidak hilang. Bedakan ID item komisi dari nomor pesanan yang dapat memuat beberapa item.
- Kolom ordered_at adalah tanggal transaksi. Filter kas memakai paid_at. Jika berkas asli hanya menyediakan pembayaran agregat, simpan di tingkat akun dan jangan menggabungkannya dengan item yang sudah tercakup.
- Jika tidak ada nomor revisi dari sumber, gunakan waktu pembaruan resmi atau persetujuan perubahan manual. Jangan menebak urutan dari nama berkas.
- Jangan mengirim email atau pesan dari data demo, data historis, atau pemrosesan ulang.
