"""Ambil gempa 30 hari terakhir dari USGS ke raw_gempa.usgs. VERSI AWAL: jalan, tapi belum aman diulang.

Yang kamu perbaiki di Tahap 2:
- jalankan dua kali, dan gempanya jadi dobel. Kolom `id` ada; pakai sebagai kunci;
- magnitudo bisa direvisi berbulan-bulan kemudian. Bandingkan kolom `updated`: versi baru menang, versi lama tidak boleh menimpa;
- simpan semua versi yang pernah terlihat di raw_gempa.usgs_versi (id, updated);
- muatan pertama mengambil sejak 2020 (USGS menolak hasil di atas 20.000 gempa, jadi ambil per tahun);
  muatan berikutnya hanya yang berubah. Petunjuk: parameter `updatedafter`.

Sumber: U.S. Geological Survey, https://earthquake.usgs.gov/fdsnws/event/1/ (data publik).
"""
import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb
import requests

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
KOTAK = {"minlatitude": -11, "maxlatitude": 6, "minlongitude": 95, "maxlongitude": 141, "minmagnitude": 4.5}


def panggil(param):
    r = requests.get(URL, params={"format": "geojson", **KOTAK, **param}, timeout=90)
    r.raise_for_status()
    return r.json()["features"]


def simpan(gudang, gempa):
    con = duckdb.connect(str(gudang))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw_gempa")
    con.execute("CREATE TABLE IF NOT EXISTS raw_gempa.usgs (id VARCHAR, updated BIGINT, isi JSON)")
    con.executemany("INSERT INTO raw_gempa.usgs VALUES (?, ?, ?)", [[g["id"], g["properties"]["updated"], json.dumps(g)] for g in gempa])
    n = con.execute("SELECT count(*) FROM raw_gempa.usgs").fetchone()[0]
    con.close()
    return n


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--gudang", default="warehouse.duckdb")
    a.add_argument("--berkas", help="muat berkas GeoJSON, tanpa internet")
    arg = a.parse_args()
    if arg.berkas:
        gempa = json.loads(Path(arg.berkas).read_text(encoding="utf-8"))["features"]
    else:
        gempa = panggil({"starttime": f"{datetime.now(timezone.utc) - timedelta(days=30):%Y-%m-%d}"})
    print(simpan(arg.gudang, gempa), "baris di raw_gempa.usgs")
