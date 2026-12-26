# Angka yang bisa dibandingkan

*Data  /  Definisi dan validasi*

**Setiap metrik menyimpan sumber, definisi asli, cakupan akun atau konten, awal dan akhir periode, satuan, serta kapan data diambil. Tampilkan label asli jika pemetaan belum pasti.**


|Metrik|Aturan hitung dan tampilan|
|---|---|
|Tayangan|Pakai definisi sumber. Untuk total kumulatif pilih catatan terakhir per konten pada batas waktu. Jangan menjumlahkan catatan harian kumulatif.|
|Jangkauan|Gunakan jangkauan unik pada cakupan yang dilaporkan. Orang yang sama bisa melihat dua unggahan. Jangan menjumlahkan jangkauan unggahan sebagai audiens unik akun.|
|Interaksi|Suka + komentar + bagikan + simpan hanya jika keempat komponen tersedia dan perhitungan diizinkan. Jika kurang, tampilkan komponen yang ada tanpa total lengkap.|
|Rasio interaksi|100 × interaksi / jangkauan pada konten dan periode sama. Jika jangkauan 0, hilang, atau perhitungan dibatasi, tampilkan “Tidak tersedia”. Contoh A 6% dan B 10%.|
|Pertanyaan beli|Hitung ID komentar unik yang cocok dengan kategori harga, tautan atau stok. Pembagi untuk proporsi adalah jumlah komentar unik yang dianalisis. Pisahkan hasil aturan dari hasil tinjauan manusia.|
|Profil audiens|Tampilkan negara, wilayah atau kota, kelompok umur, dan gender sesuai agregat resmi. Bedakan pengikut dari penonton. Sembunyikan irisan yang tidak diberikan sumber.|

## Periode dan kualitas data

Pada MVP, filter tanggal unggah memilih kumpulan konten. Angka di tiap baris menunjukkan total terakhir yang tercatat. Untuk grafik perubahan harian, butuh data harian atau dua catatan kumulatif yang sebanding. Tandai koreksi negatif untuk ditinjau.

Simpan waktu dalam UTC dan tampilkan dalam Asia/Jakarta. Bedakan angka nol, data belum diambil, metrik yang tidak didukung, dan data yang dibatasi. Jangan menyimpulkan usia, gender, atau wilayah seseorang dari nama dan teks komentarnya.

> **Uji sederhana**  
> Jika jumlah tayangan A berubah dari 10.000 menjadi 12.000, tampilkan 12.000 sebagai total dan 2.000 sebagai perubahan antarcatatan. Pertahankan 0 sebagai angka sah ketika sumber benar-benar mengirim nol.
