# Rencana setelah MVP

Urutan berikut bergantung pada hasil uji coba. Pilih satu pekerjaan pada satu waktu. Tunda estimasi jam sampai ada contoh data dan hasil pengujian akses. ID T28 di Backlog.csv menjadi titik keputusan pertama.

| ID | Hasil yang ingin dicapai | Syarat mulai | Uji penerimaan |
|---|---|---|---|
| P1-01 | Hubungkan akun Instagram Professional milik pengguna | Pilih satu jalur login yang cocok dengan akun, catat izin serta versi API | Hubungkan, baca satu konten, putuskan akses, lalu pastikan pengambilan data berhenti |
| P1-02 | Perbarui performa tanpa unggah CSV | P1-01, hak penyimpanan dan pemetaan ID valid | Dua pengambilan identik tidak menggandakan data. Perbedaan dengan laporan resmi dijelaskan menurut waktu dan definisi |
| P1-03 | Lihat negara, kota atau wilayah, kelompok umur dan gender | P1-01, contoh respons agregat tersedia | Pengguna bisa membedakan pengikut, penonton dan audiens yang dijangkau. Bagian yang dibatasi terlihat sebagai tidak tersedia |
| P1-04 | Terima komentar baru dan beri tahu pemilik | P1-01, izin peristiwa, alamat pemilik terverifikasi, pengiriman uji ke kotak simulasi | Peristiwa yang sama tiga kali hanya menghasilkan satu notifikasi. Impor lama dan akun yang dijeda tidak memicu pengiriman |
| P1-05 | Sinkronkan satu sumber komisi | Pilih Shopee atau TikTok Shop berdasarkan volume pilot dan hak akses | Cocokkan transaksi dibatalkan, dibayar, direvisi dan tanpa kode. Jika laporan tidak memuat pencairan, minta bukti pencairan terpisah |
| P1-06 | Ubah brief kreator menjadi draf caption terarah | Brief dan transkrip yang boleh digunakan, daftar klaim yang sudah diverifikasi | Dua draf dapat diedit, setiap kata kunci memiliki bukti teks, dan sistem tidak mengarang harga, diskon, atau tren |
| P2-01 | Kurangi kesalahan pengelompokan komentar | Label manusia dengan hak penggunaan jelas, contoh kesalahan aturan cukup | Bandingkan baseline, model klasik dan model bahasa pada data uji yang sama. Tampilkan hasil tiap kelas dan biaya |
| P2-02 | Buat ringkasan perubahan pola mingguan | P2-01 atau aturan yang terbukti berguna | Setiap temuan bisa ditelusuri ke periode, jumlah, pembagi, contoh komentar, serta satu tindakan. Bila sampel terbatas, gunakan keterangan keterbatasan |
| P2-03 | Kirim balasan privat atau email atas permintaan | Dukungan kanal terverifikasi, pengujian izin, persetujuan sesuai tujuan, batas frekuensi dan kontrol berhenti | Tidak ada pengiriman tanpa izin. Uji pencabutan saat tugas masih mengantre, kedaluwarsa, dan hasil kirim tidak pasti |
| P2-04 | Tambah sumber berikutnya | Ada permintaan pengguna, biaya dalam batas, dan matriks akses lengkap | Integrasikan satu sumber per iterasi. Mulai dari YouTube bila permintaan terbesar adalah monetisasi video. Nilai kembali Facebook Pages, Threads, X dan marketplace kedua setelahnya |
| P2-05 | Buka penggunaan untuk beberapa klien | Kebutuhan berbayar terkonfirmasi, model akses dan pemulihan data lolos uji | Anggota satu organisasi tidak dapat melihat, mengekspor atau mengubah data organisasi lain. Peran pemilik, admin dan pembaca diuji terpisah |

## Contoh uji asisten caption

Brief simulasi menyebut video membandingkan tas M dan L berdasarkan kapasitas. Tujuannya membantu calon pembeli memilih ukuran. Tidak ada data harga, stok, atau diskon.

- **AIDA** — “Tas M atau L untuk kegiatan harianmu? Lihat perbandingan kapasitas keduanya di video ini. Pilih yang muat untuk barang bawaanmu. Tulis UKURAN kalau kamu ingin panduannya.”
- **PAS** — “Sering bingung menentukan ukuran tas? Kalau terlalu kecil, barang penting bisa tertinggal. Cek perbandingan kapasitas M dan L di video ini sebelum memilih.”
- **Kata kunci dan tagar** — “perbandingan kapasitas tas” dan “tas M atau L” berasal dari brief. Uji #UkuranTas dan #TipsMemilihTas. Pisahkan saran semantik dari data volume pencarian.
- **Penilaian** — Minta pemilik menilai ketepatan fakta, kesesuaian nada, kejelasan ajakan, dan banyaknya suntingan. Hentikan publikasi bila ada klaim tanpa sumber. Penerbitan tetap manual.

## Contoh alur email kepada audiens

1. Komentar “KATALOG” pada konten yang memiliki aturan aktif membuat satu tugas. Abaikan pesan lama, penolakan, dan pengulangan.
2. Setelah pemeriksaan syarat kanal, tawarkan tautan ke formulir permintaan katalog melalui balasan yang diizinkan. Bila fitur tidak didukung, pemilik meninjau draf secara manual.
3. Formulir meminta alamat email untuk pengiriman katalog. Pisahkan pilihan opsional untuk promosi selanjutnya. Simpan tujuan, waktu persetujuan dan versi teks yang diperlihatkan.
4. Setelah verifikasi alamat, kirim katalog yang diminta satu kali. Gunakan kunci unik permintaan dan simpan ID kirim dari penyedia. Jangan mencoba ulang secara otomatis jika hasil kirim belum pasti.
5. Untuk promosi berikutnya, periksa persetujuan khusus dan status berhenti berlangganan sekali lagi sebelum mengirim. Jangan menambahkan penerima katalog ke daftar promosi secara otomatis.
