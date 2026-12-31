"""Ambil 15 gempa M5,0+ terkini dari BMKG ke raw_gempa.bmkg.

BMKG hanya menampilkan 15 gempa terakhir. Yang sudah tergeser tidak bisa diambil lagi, jadi respons mentahnya disimpan dulu sebagai
berkas per hari di data/bmkg/ (landing), baru dimuat ke gudang. Gudang boleh hilang; berkasnya yang jadi arsip.

Sumber: BMKG (Badan Meteorologi, Klimatologi, dan Geofisika), https://data.bmkg.go.id. Batasnya 60 permintaan per menit per IP,
dan BMKG wajib ditulis sebagai sumber.
"""
import argparse
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb
import requests

URL = "https://www.bmkg.go.id/publik/gempa/m5"
WIB = timezone(timedelta(hours=7))


def unduh(folder, coba=4):
    for i in range(coba):
        try:
            r = requests.get(URL, timeout=(15, 45))
            r.raise_for_status()
            isi = r.json()
            isi["Infogempa"]["gempa"]  # bentuknya berubah = berhenti di sini, sebelum arsipnya tertulis
            break
        except (requests.RequestException, KeyError, ValueError):
            if i == coba - 1:
                raise
            time.sleep(3 * 2 ** i)
    folder.mkdir(parents=True, exist_ok=True)
    tujuan = folder / f"{datetime.now(WIB):%Y-%m-%d}.json"
    tujuan.write_text(json.dumps(isi, ensure_ascii=False, indent=1), encoding="utf-8")
    return tujuan


def muat(gudang, folder):
    """Muat semua berkas di folder. Kunci = waktu dan koordinat, karena BMKG tidak memberi id gempa."""
    con = duckdb.connect(str(gudang))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw_gempa")
    con.execute("""CREATE TABLE IF NOT EXISTS raw_gempa.bmkg (waktu VARCHAR, koordinat VARCHAR, isi JSON, berkas VARCHAR,
                   PRIMARY KEY (waktu, koordinat))""")
    for f in sorted(Path(folder).glob("*.json")):
        for g in json.loads(f.read_text(encoding="utf-8"))["Infogempa"]["gempa"]:
            con.execute("INSERT OR REPLACE INTO raw_gempa.bmkg VALUES (?, ?, ?, ?)",
                        [g["DateTime"], g["Coordinates"], json.dumps(g, ensure_ascii=False), f.name])
    n = con.execute("SELECT count(*) FROM raw_gempa.bmkg").fetchone()[0]
    con.close()
    return n


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--gudang", default="warehouse.duckdb")
    a.add_argument("--folder", default="data/bmkg")
    a.add_argument("--tanpa-unduh", action="store_true")
    arg = a.parse_args()
    if not arg.tanpa_unduh:
        unduh(Path(arg.folder))
    print(f"BMKG: {muat(arg.gudang, arg.folder)} gempa tersimpan")
