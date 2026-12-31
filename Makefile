# Satu pintu untuk semua langkah. Sama di laptop, Codespaces, GitHub Actions, dan Airflow.
PY ?= python
export GUDANG ?= $(abspath warehouse.duckdb)
export DBT_PROFILES_DIR := $(abspath dbt_gempa)
export DO_NOT_TRACK := 1

.PHONY: ingest contoh dbt laporan semua semua-contoh uji cek bersih

ingest:          ## ambil gempa baru dan yang direvisi dari USGS, dan 15 gempa terkini dari BMKG
	$(PY) ingest/ambil_usgs.py --gudang $(GUDANG)
	$(PY) ingest/ambil_bmkg.py --gudang $(GUDANG) --folder data/bmkg

contoh:          ## muat data contoh dari repo, tanpa internet
	$(PY) ingest/ambil_usgs.py --gudang $(GUDANG) --berkas data/contoh/usgs.json
	$(PY) ingest/ambil_bmkg.py --gudang $(GUDANG) --folder data/contoh/bmkg --tanpa-unduh

dbt:             ## seed, model, dan tes
	cd dbt_gempa && dbt build

laporan:         ## tulis laporan/LAPORAN.md dan petanya
	$(PY) laporan/buat_laporan.py --gudang $(GUDANG)

semua: ingest dbt laporan
semua-contoh: contoh dbt laporan

uji:             ## tes Python untuk skrip ingest
	$(PY) -m pytest -q tests

cek:             ## cek mandiri: mana syarat proyek yang sudah lulus
	$(PY) cek.py

bersih:
	rm -f $(GUDANG) $(GUDANG).wal
