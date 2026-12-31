# Desain: pantau gempa

## Pemakai dan keputusannya

Tim operasional perusahaan yang punya cabang di banyak kota. Tiap pagi mereka memutuskan cabang mana yang dihubungi untuk menanyakan kondisi bangunan
dan stok. Daftarnya harus pendek dan alasannya terlihat.

## Grain

- `fct_gempa`: satu baris per gempa, versi terakhir dari USGS.
- `mart_lokasi_perlu_dicek`: satu baris per lokasi dan gempa yang memenuhi aturan jarak.
- `mart_banding_sumber`: satu baris per gempa menurut BMKG, dengan pasangannya di USGS kalau ada.

## Kenapa begini

**Watermark `updated`.** Kalau yang dipakai waktu gempa, revisi untuk gempa bulan lalu tidak pernah terambil. USGS menyediakan parameter
`updatedafter`, jadi permintaan harian cukup mengambil yang berubah. Permintaan ditumpangkan satu jam dan di-upsert, supaya perubahan tepat di batas
waktu tidak hilang.

**Semua versi disimpan.** Tabel utama hanya berisi versi terakhir supaya mudah dipakai. Versi lama tetap ada di `usgs_versi` untuk menjawab "kenapa
angka di laporan kemarin berbeda?".

**Arsip berkas untuk BMKG.** Gempa yang sudah tergeser dari daftar 15 tidak bisa diminta ulang. Berkas mentah per hari membuat gudang bisa dibangun ulang
kapan saja.

**Aturan 100 km dan 300 km.** Ini aturan contoh untuk menyusun daftar telepon, dan disimpan sebagai variabel supaya bisa diubah. Guncangan yang terasa
juga bergantung pada kedalaman, tanah, dan bangunan, jadi angka ini tidak boleh dibaca sebagai ukuran bahaya.

## Kalau gagal

| Yang gagal | Akibat | Yang dilakukan |
|---|---|---|
| USGS tidak bisa dihubungi | Dicoba empat kali, lalu berhenti | Muatan berikutnya mulai dari watermark lama, tidak ada yang hilang |
| Pipeline mati beberapa hari | Gempa BMKG yang tergeser dari daftar 15 hilang | Jalankan minimal sekali sehari |
| Bentuk respons BMKG berubah | Ingest berhenti sebelum menulis arsip | Sesuaikan `ambil_bmkg.py` |

## Batasan

- Hanya gempa M4,5 ke atas di kotak 11°LS sampai 6°LU dan 95° sampai 141°BT, jadi sebagian gempa Filipina dan Timor-Leste ikut masuk.
- Gempa yang dihapus USGS dari katalognya tidak otomatis terhapus di gudang.
- Di GitHub Actions gudang dibangun dari nol tiap hari. Riwayat revisi baru terkumpul di mesin yang menyimpan `warehouse.duckdb`.
