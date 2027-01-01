# Pantau gempa (kerangka)

Proyek portofolio data engineering dengan data asli: ribuan gempa di sekitar Indonesia sejak 2020, dari USGS dan BMKG. Pipeline yang kamu
bangun menjawab pertanyaan tim operasional: **cabang di kota mana yang perlu dihubungi sesudah gempa?**

Kerangka ini sudah jalan untuk satu sumber, tapi belum aman diulang dan tanggalnya masih salah. Pekerjaanmu membetulkannya, menambah sumber
kedua, lalu membuatnya jalan sendiri tiap hari.

> Hasil proyek ini latihan data, bukan peringatan dini. Tulis kalimat ini juga di laporanmu. Untuk keselamatan, ikuti [BMKG](https://www.bmkg.go.id).

## Mulai

1. Klik **Use this template → Create a new repository**, lalu buka repo barumu di Codespaces atau laptop (Python 3.12).
2. Pasang paket dan jalankan dengan data contoh:

   ```bash
   pip install -r requirements.txt
   make semua-contoh
   make cek
   ```

`make cek` menulis `LULUS` atau `BELUM` untuk tujuh syarat. Di awal hampir semuanya masih `BELUM`, dan itu wajar.

## Tahapnya

| Tahap | Yang jadi | Cek yang jadi LULUS |
|---|---|---|
| 1. Kenali datanya | `docs/desain.md` terisi: pemakai, grain, dan tiga keanehan data yang kamu temukan | - |
| 2. Ingest USGS yang aman diulang | kunci, upsert, riwayat versi, muatan bertahap, tiga tes baru | ingest dua kali, revisi masuk dan riwayat tersimpan |
| 3. Sumber kedua: BMKG | arsip per hari dan tabel `raw_gempa.bmkg` | - |
| 4. Model dan mart | fakta dengan tanggal WIB dan tiga mart, beserta tesnya | satu baris per gempa, tanggal WIB, jarak, dua sumber dicocokkan |
| 5. Laporan | `make laporan` menghasilkan peta dan `laporan/LAPORAN.md` | laporan ada |
| 6. Jalan sendiri | workflow terjadwal di GitHub Actions, dan DAG Airflow | - |
| 7. README | README ini diganti dengan ceritamu sendiri | - |

Panduan tiap tahap ada di LMS, kelas Bootcamp Data Engineering, sesi **Proyek data asli**.

## Nama tabel yang diharapkan

`make cek` dan `laporan/buat_laporan.py` membaca nama tabel dan kolom ini. Isinya kamu yang menulis.

| Tabel di skema `marts` | Kolom |
|---|---|
| `fct_gempa` | `gempa_id`, `waktu_utc`, `waktu_wib`, `tanggal_wib`, `magnitudo`, `kedalaman_km`, `lintang`, `bujur`, `tempat`, `hari_sampai_revisi_terakhir` |
| `mart_lokasi_perlu_dicek` | `lokasi_id`, `kota`, `gempa_id`, `tanggal_wib`, `waktu_wib`, `magnitudo`, `jarak_km`, `kedalaman_km` |
| `mart_banding_sumber` | `waktu_wib`, `wilayah`, `magnitudo_bmkg`, `gempa_id`, `magnitudo_usgs`, `selisih_detik`, `selisih_magnitudo` |
| `mart_revisi` | `gempa_id`, `magnitudo_awal`, `magnitudo_akhir`, `perubahan`, `jumlah_versi` |

Macro `jarak_km(lat1, lon1, lat2, lon2)` dan daftar kota di `seeds/lokasi.csv` sudah disediakan.

## Contoh hasil jadi

Branch [`contoh-jadi`](https://github.com/mfauzansn/pantau-gempa/tree/contoh-jadi) berisi satu cara menyelesaikannya. Buka sesudah kamu mencoba tiap tahap sendiri. Kalau dipakai untuk
portofolio, tulis bagian mana yang kamu kerjakan dan apa yang kamu ubah, karena itulah yang ditanyakan saat interview.

## Sumber data

- U.S. Geological Survey, [Earthquake Catalog API](https://earthquake.usgs.gov/fdsnws/event/1/), data publik.
- BMKG (Badan Meteorologi, Klimatologi, dan Geofisika), [Data Gempabumi Terbuka](https://data.bmkg.go.id/gempabumi/). BMKG wajib ditulis sebagai sumber.

USGS dan BMKG tidak terlibat dalam proyek ini.
