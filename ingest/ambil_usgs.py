"""Ambil gempa di sekitar Indonesia dari USGS ke raw_gempa, hanya yang baru atau yang direvisi.

Magnitudo dan lokasi gempa bisa berubah berbulan-bulan sesudah kejadian. Karena itu watermark-nya kolom `updated`, bukan waktu
gempa: kalau memakai waktu gempa, revisi untuk gempa lama tidak pernah terambil.

- raw_gempa.usgs        : satu baris per gempa, versi terakhir;
- raw_gempa.usgs_versi  : semua versi yang pernah terlihat, supaya perubahannya bisa ditelusuri;
- permintaan ditumpangkan satu jam dari watermark, lalu di-upsert, jadi tidak ada yang terlewat dan tidak ada yang dobel;
- watermark dibaca dari data yang sudah tersimpan, jadi muatan yang gagal otomatis diulang dari titik lama.

Sumber: U.S. Geological Survey, https://earthquake.usgs.gov/fdsnws/event/1/ (data publik).
"""
import argparse
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb
import requests

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
KOTAK = {"minlatitude": -11, "maxlatitude": 6, "minlongitude": 95, "maxlongitude": 141, "minmagnitude": 4.5}
MULAI = 2020
BATAS = 20000  # USGS menolak permintaan yang hasilnya lebih banyak dari ini


def siapkan(con):
    con.execute("CREATE SCHEMA IF NOT EXISTS raw_gempa")
    con.execute("""CREATE TABLE IF NOT EXISTS raw_gempa.usgs
                   (id VARCHAR PRIMARY KEY, updated BIGINT, isi JSON, _dimuat_pada TIMESTAMP)""")
    con.execute("""CREATE TABLE IF NOT EXISTS raw_gempa.usgs_versi
                   (id VARCHAR, updated BIGINT, isi JSON, _dimuat_pada TIMESTAMP, PRIMARY KEY (id, updated))""")


def panggil(param, coba=4):
    for i in range(coba):
        try:
            r = requests.get(URL, params={"format": "geojson", "orderby": "time-asc", **KOTAK, **param}, timeout=(15, 90))
            r.raise_for_status()
            isi = r.json()["features"] if r.status_code != 204 else []
            if len(isi) >= BATAS:
                raise SystemExit("Hasilnya terpotong di batas USGS. Perkecil rentang waktunya.")
            return isi
        except requests.RequestException:
            if i == coba - 1:
                raise
            time.sleep(3 * 2 ** i)


def simpan(con, gempa):
    """Kembalikan (baru, direvisi)."""
    sekarang = datetime.now(timezone.utc).replace(tzinfo=None)
    baris = [[g["id"], g["properties"]["updated"], json.dumps(g)] for g in gempa]
    con.execute("BEGIN")
    try:
        con.execute("CREATE OR REPLACE TEMP TABLE datang (id VARCHAR, updated BIGINT, isi JSON)")
        if baris:
            con.execute("""INSERT INTO datang SELECT u->>'$[0]', (u->>'$[1]')::BIGINT, (u->>'$[2]')::JSON
                           FROM (SELECT unnest(from_json(?, '["JSON"]')) AS u)""", [json.dumps(baris)])
        baru = con.execute("SELECT count(*) FROM datang ANTI JOIN raw_gempa.usgs USING (id)").fetchone()[0]
        revisi = con.execute("SELECT count(*) FROM datang d JOIN raw_gempa.usgs l USING (id) WHERE d.updated > l.updated").fetchone()[0]
        con.execute("INSERT OR IGNORE INTO raw_gempa.usgs_versi SELECT *, ?::TIMESTAMP FROM datang", [sekarang])
        # Versi yang lebih tua tidak boleh menimpa yang lebih baru, misalnya kalau berkas lama dimuat ulang.
        con.execute("""INSERT INTO raw_gempa.usgs SELECT *, ?::TIMESTAMP FROM datang
                       ON CONFLICT (id) DO UPDATE SET updated = excluded.updated, isi = excluded.isi, _dimuat_pada = excluded._dimuat_pada
                       WHERE excluded.updated > usgs.updated""", [sekarang])
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise
    return baru, revisi


def jalan(gudang, berkas=None):
    con = duckdb.connect(str(gudang))
    try:
        siapkan(con)
        if berkas:
            return simpan(con, json.loads(Path(berkas).read_text(encoding="utf-8"))["features"])
        wm = con.execute("SELECT max(updated) FROM raw_gempa.usgs").fetchone()[0]
        if wm is None:  # muatan pertama: per tahun, supaya tidak ada permintaan yang mendekati batas
            baru = 0
            for tahun in range(MULAI, datetime.now(timezone.utc).year + 1):
                baru += simpan(con, panggil({"starttime": f"{tahun}-01-01", "endtime": f"{tahun + 1}-01-01"}))[0]
            return baru, 0
        sejak = datetime.fromtimestamp(wm / 1000, timezone.utc) - timedelta(hours=1)
        return simpan(con, panggil({"starttime": f"{MULAI}-01-01", "updatedafter": sejak.strftime("%Y-%m-%dT%H:%M:%S")}))
    finally:
        con.close()


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--gudang", default="warehouse.duckdb")
    a.add_argument("--berkas", help="muat berkas GeoJSON, tanpa internet")
    arg = a.parse_args()
    baru, revisi = jalan(arg.gudang, arg.berkas)
    print(f"USGS: {baru} gempa baru, {revisi} direvisi")
