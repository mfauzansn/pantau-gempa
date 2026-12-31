# Pantau gempa

Pipeline harian yang mengumpulkan gempa di sekitar Indonesia dari dua sumber, lalu menjawab pertanyaan tim operasional:
**cabang di kota mana yang perlu dihubungi sesudah gempa?**

Hasil terbarunya: [laporan/LAPORAN.md](laporan/LAPORAN.md)

![Peta gempa di sekitar Indonesia](laporan/peta.svg)

> Ini latihan data, bukan peringatan dini. Untuk keselamatan, ikuti [BMKG](https://www.bmkg.go.id).
>
> Repo ini **contoh hasil jadi** untuk proyek portofolio Bootcamp Data Engineering anakdata. Kerangka untuk dikerjakan sendiri ada di
> branch [`main`](../../tree/main).

## Alurnya

```mermaid
flowchart LR
  A[USGS API] -->|updatedafter, lalu upsert| B[(raw_gempa.usgs)]
  A --> V[(usgs_versi: semua revisi)]
  C[BMKG: 15 gempa terakhir] -->|arsip per hari| L[data/bmkg/*.json]
  L --> D[(raw_gempa.bmkg)]
  B --> E[fct_gempa]
  E --> F[mart_lokasi_perlu_dicek]
  E --> G[mart_banding_sumber]
  D --> G
  V --> H[mart_revisi]
  F --> R[LAPORAN.md]
  G --> R
```

DuckDB, dbt, Python, GitHub Actions. Tidak ada server dan tidak ada API key.

## Menjalankan

```bash
pip install -r requirements.txt
make semua          # muatan pertama mengambil gempa sejak 2020, berikutnya hanya yang baru atau direvisi
make semua-contoh   # sama, dengan data contoh dari repo, tanpa internet
make uji            # tes ingest
make cek            # tujuh cek terhadap hasil akhirnya
```

## Keputusan yang diambil

| Masalah di data | Yang dilakukan |
|---|---|
| Magnitudo dan lokasi direvisi, kadang berbulan-bulan kemudian | Watermark memakai kolom `updated`, dan semua versi disimpan di `usgs_versi` |
| BMKG hanya menampilkan 15 gempa terakhir | Respons harian diarsipkan sebagai berkas sebelum dimuat |
| BMKG dan USGS tidak punya id bersama | Dicocokkan lewat waktu (60 detik) dan jarak (200 km); yang tidak ketemu tetap ditampilkan |
| Waktu USGS dalam UTC | Tanggal WIB dihitung sekali di staging. Lebih dari seperempat gempa jatuh di tanggal yang berbeda |

Alasan lengkap dan batasannya ada di [docs/desain.md](docs/desain.md).

## Sumber data

- U.S. Geological Survey, [Earthquake Catalog API](https://earthquake.usgs.gov/fdsnws/event/1/), data publik.
- BMKG (Badan Meteorologi, Klimatologi, dan Geofisika), [Data Gempabumi Terbuka](https://data.bmkg.go.id/gempabumi/).

Koordinat kota di `dbt_gempa/seeds/lokasi.csv` adalah titik pusat kota yang dibulatkan. USGS dan BMKG tidak terlibat dalam proyek ini.
