# Kontrak REST v1

Prefix semua path di bawah adalah `/api/v1`. Hanya GET /health yang sudah tersedia. Baris lainnya menetapkan target T02–T05. Usulan tambahan untuk persetujuan pemilik ditandai tersendiri. ID internal UUID berbentuk string. Timestamp RFC3339 dengan offset. JSON untuk request/response kecuali file multipart dan respons 204.

**DRAFT T03–T05.** Seluruh rincian kontrak data baru pada halaman ini menunggu pemeriksaan sumber dan persetujuan pemilik. Angka fixture adalah simulasi internal. Lihat [daftar keputusan](DECISIONS.md).

## Aturan yang berlaku untuk seluruh tabel

- Publik dapat diakses tanpa sesi. Privat memerlukan cookie sesi aktif, termasuk saat data kosong. Untuk path akun, periksa kepemilikan sebelum membaca data atau memproses isi impor. ID asing/tidak ditemukan menghasilkan 404 identik. Daftar akun hanya memuat milik pemanggil. Body kosong untuk semua GET dan DELETE. Parameter yang diterima tercantum pada baris masing-masing.
- Semua permintaan analitik memerlukan query from dan to dengan from < to. Rentang setengah terbuka dan offset wajib (encode tanda + di URL). Parameter path id adalah ID akun, content_id adalah ID anak. Data ukur yang tidak tersedia bernilai null. Daftar kosong bernilai [].
- Daftar contents dan comments memakai query cursor opsional, 25 item per halaman, respons next_cursor berupa string opak atau null pada akhir. Validasi cursor terhadap akun, filter, urutan dan kunci terakhir. Cursor salah menghasilkan 422. Antarhalaman memakai filter dan urutan sama. Endpoint lain mengembalikan hasil lengkap tanpa paginasi.
- Kesalahan terencana berbentuk `{"code":"invalid_input","message":"Masukan tidak valid","request_id":"…","row":2}`. row opsional khusus validasi CSV. Kode HTTP: 401 invalid_session atau invalid_credentials, 403 invalid_origin atau invalid_csrf, 404 not_found, 409 import_conflict, 413 file_too_large atau too_many_rows, 422 invalid_input, 429 rate_limited beserta Retry-After, 500 internal_error tanpa detail internal. Validasi tipe dan parameter juga memakai envelope ini pada rute yang direncanakan.
- Dalam skema ringkas di bawah, tanda ? berarti nilai nullable. items adalah array. Semua respons sukses 200 kecuali dinyatakan lain. Nilai numerik diserialisasi sebagai angka JSON.

## Sesi dan akun

**APPROVED.** UI pada `http://localhost:5173` mengakses path relatif seperti `/api/v1/session`. Untuk mutasi melalui proxy, FastAPI memeriksa `Origin: http://localhost:5173` dan, jika memerlukan sesi, `X-CSRF-Token` milik sesi aktif. Semua respons autentikasi dan sesi, termasuk respons gagal dan logout, memakai `Cache-Control: no-store`. [Ketentuan CORS dan cookie](security.md#browser-origin-dan-csrf)

| Metode, path, akses | Input | Respons sukses | Kesalahan dan kriteria penerimaan |
|---|---|---|---|
| GET /health, publik | Tanpa parameter | {status:"ok"} | Tetap 200 tanpa DB dan akun. Tidak membaca data pemilik. |
| POST /session, publik | JSON email:string dan password:string, header Origin | {csrf_token:string} dan Set-Cookie, Cache-Control: no-store | 401 generik untuk kredensial salah, 403 Origin, 422 field kosong/hilang, 429 rate_limited dengan Retry-After bila kuota pasangan atau IP penuh. Login sukses merotasi sesi setelah finalisasi reservasi. |
| GET /session, privat (APPROVED) | Tanpa parameter | {csrf_token:string} | Token sesi sendiri dapat diambil setelah reload, Cache-Control: no-store. Sesi hilang/kedaluwarsa 401. |
| DELETE /session, privat | Origin dan X-CSRF-Token | 204 tanpa body, hapus cookie | 401 sesi, 403 Origin/token. Pemakaian ulang sesi yang dicabut menghasilkan 401. |
| GET /accounts, privat | Tanpa parameter | {items:[{id,platform:string,label:string,last_sync_at:timestamp?,source_status:string}]} | 401 sesi. Akun baru pending dengan waktu null. Nol akun menghasilkan items kosong, akun B absen dari hasil A. Urut id menaik. |

**PROPOSED** untuk POST /session jika reservasi kedaluwarsa selama verifikasi: 503 tanpa cookie sesi. **BLOCKED** untuk penetapan respons final sampai pemilik menyetujui usulan. [Transaksi login](security.md#pembatas-login-di-postgresql)

## Data per akun (DRAFT T03–T05)

Semua baris di bawah privat dan mewarisi 401, 404 untuk akun/anak, serta 422 untuk input invalid. Nama path relatif terhadap `/accounts/{id}`. Untuk daftar dan detail, timestamp mengacu ke [aturan pengukuran](backend.md).

| Metode dan path | Query atau body | Respons sukses | Penerimaan tambahan |
|---|---|---|---|
| POST /imports | Multipart kind=metrics/comments/audience dan file, header Origin dan X-CSRF-Token | {inserted:int,skipped:int} | 403 Origin/token, 409 konflik, 413 batas, 422 kosong/header/referensi. Impor ulang identik tidak menggandakan data. Baris invalid membatalkan seluruh berkas. |
| GET /overview | from,to | {views_delta:int?,eligible_contents:int,total_contents:int,last_snapshot_at:timestamp?,reason:string?} | Akun kosong menghasilkan null,0,0,null,no_valid_pairs. Fixture 2 Desember WIB menghasilkan +250, 1/1 dan reason null. |
| GET /contents | from,to,cursor opsional | {items:[ContentSummary],next_cursor:string?} | Urut views_delta turun, null terakhir, lalu id menaik. Fixture menghasilkan interactions 80, ER 10. Daftar kosong berakhir dengan cursor null. |
| GET /contents/{content_id} | from,to | {id,title:string,baseline:Snapshot?,snapshots:[Snapshot]} | Anak harus berada di akun URL. baseline terakhir sebelum from terpisah dari deret dalam periode yang urut naik. Konten ada tanpa pengukuran menghasilkan snapshots kosong. |
| GET /comments | from,to,cursor opsional, q dan topic opsional | {items:[{id,body:string,created_at:timestamp,topics:[string]}],topic_counts:object,sample_size:int,next_cursor:string?} | q mencari substring literal tanpa membedakan kapitalisasi. topic adalah label kamus persis. Gabungkan filter dengan AND. Urut created_at turun lalu id menaik. topic_counts memetakan tema ke hitungan seluruh filter. Fixture tanpa filter teks menghasilkan jadwal=1 dari 2. Kosong menghasilkan {}, ukuran 0. |
| GET /audience | from,to,population,dimension | {items:[{bucket:string,value:number,unit:string}]} | Cocokkan periode persis. Urut bucket lalu unit menaik. Fixture followers/country memberi ID=75 percent. Periode atau kombinasi valid tanpa data menghasilkan []. Nilai filter di luar kosakata CSV menghasilkan 422. |

ContentSummary memuat id, title, baseline_at:timestamp?, captured_at:timestamp?, views_delta:int?, reach:int?, likes:int?, comments_count:int?, shares:int?, saves:int?, interactions:int?, engagement_rate_pct:number? dan reason:string?. Snapshot memuat captured_at dan enam metrik nullable dari CSV metrics. Cakupan, alasan delta, nilai negatif dan pembagi nol mengikuti [rumus backend](backend.md). Detail dan ringkasan menggunakan snapshot yang sama.

## OpenAPI dan handoff

Pada T06 ekspor skema dari aplikasi teruji ke `docs/openapi/v1.json` (lokasi rencana). Cocokkan skema respons, contoh fixture dan keadaan kosong dengan [handoff desain](design/HANDOFF.md). Simpan revisi minor kompatibel dalam v1, dokumentasikan perubahan dan uji konsumen. Perubahan yang memutus kontrak memerlukan versi path dan berkas baru serta persetujuan sebelum integrasi.
