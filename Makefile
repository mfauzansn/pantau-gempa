# Satu pintu untuk semua langkah. Sama di laptop, Codespaces, GitHub Actions, dan Airflow.
PY ?= python
export GUDANG ?= $(abspath warehouse.duckdb)
export DBT_PROFILES_DIR := $(abspath dbt_gempa)
export DO_NOT_TRACK := 1

.PHONY: ingest contoh dbt laporan semua semua-contoh uji cek bersih

# Tahap 3: tambahkan baris `ingest/ambil_bmkg.py` di `ingest` (--folder data/bmkg) dan `contoh` (--folder data/contoh/bmkg --tanpa-unduh).
ingest:          ## ambil gempa dari USGS
	$(PY) ingest/ambil_usgs.py --gudang $(GUDANG)

contoh:          ## muat data contoh dari repo, tanpa internet
	$(PY) ingest/ambil_usgs.py --gudang $(GUDANG) --berkas data/contoh/usgs.json

dbt:             ## seed, model, dan tes
	cd dbt_gempa && dbt build

laporan:         ## tulis laporan/LAPORAN.md dan petanya
	$(PY) laporan/buat_laporan.py --gudang $(GUDANG)

# Tambahkan `laporan` di kedua baris ini sesudah Tahap 4 selesai.
semua: ingest dbt
semua-contoh: contoh dbt

uji:             ## tes Python untuk skrip ingest
	$(PY) -m pytest -q tests

cek:             ## cek mandiri: mana syarat proyek yang sudah lulus
	$(PY) cek.py

bersih:
	rm -f $(GUDANG) $(GUDANG).wal
