"""Cek mandiri. Jalankan `make cek` sesudah `make semua` (atau `make semua-contoh`).

Yang diperiksa adalah hasilnya, jadi cara menulis kodenya bebas selama nama tabelnya sama dengan daftar di README.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

AKAR = Path(__file__).resolve().parent
GUDANG = AKAR / "warehouse.duckdb"
CONTOH = AKAR / "data" / "contoh" / "usgs.json"


def satu(sql, gudang=GUDANG):
    con = duckdb.connect(str(gudang), read_only=True)
    try:
        return con.execute(sql).fetchone()
    finally:
        con.close()


def muat(gudang, berkas):
    p = subprocess.run([sys.executable, str(AKAR / "ingest" / "ambil_usgs.py"), "--gudang", str(gudang), "--berkas", str(berkas)],
                       capture_output=True, text=True)
    assert p.returncode == 0, "ingest gagal: " + (p.stderr.strip().splitlines() or ["tanpa pesan"])[-1]


def ingest_dua_kali_tidak_dobel():
    with tempfile.TemporaryDirectory() as d:
        g = Path(d) / "g.duckdb"
        muat(g, CONTOH)
        muat(g, CONTOH)
        n, unik = satu("SELECT count(*), count(DISTINCT id) FROM raw_gempa.usgs", g)
        assert n == unik, f"{n} baris untuk {unik} gempa sesudah dimuat dua kali. Pakai id sebagai kunci."


def revisi_masuk_dan_riwayat_tersimpan():
    with tempfile.TemporaryDirectory() as d:
        g, ubah = Path(d) / "g.duckdb", Path(d) / "revisi.json"
        muat(g, CONTOH)
        isi = json.loads(CONTOH.read_text(encoding="utf-8"))
        x = isi["features"][0]
        x["properties"]["mag"], x["properties"]["updated"] = 9.1, x["properties"]["updated"] + 1000
        ubah.write_text(json.dumps({"type": "FeatureCollection", "features": [x]}), encoding="utf-8")
        muat(g, ubah)
        muat(g, CONTOH)  # berkas lama dimuat ulang: tidak boleh mengembalikan angka lama
        mag = satu(f"SELECT (isi->>'$.properties.mag')::DOUBLE FROM raw_gempa.usgs WHERE id = '{x['id']}'", g)[0]
        assert mag == 9.1, f"Magnitudo hasil revisi seharusnya 9.1, di gudang {mag}."
        versi = satu(f"SELECT count(*) FROM raw_gempa.usgs_versi WHERE id = '{x['id']}'", g)[0]
        assert versi == 2, f"Seharusnya ada dua versi tersimpan di usgs_versi, yang ada {versi}."


def satu_baris_per_gempa():
    n, unik = satu("SELECT count(*), count(DISTINCT gempa_id) FROM marts.fct_gempa")
    assert n == unik and n > 0, f"fct_gempa berisi {n} baris untuk {unik} gempa."


def tanggal_memakai_wib():
    n = satu("SELECT count(*) FROM marts.fct_gempa WHERE tanggal_wib <> CAST(waktu_utc + INTERVAL 7 HOUR AS DATE)")[0]
    beda = satu("SELECT count(*) FROM marts.fct_gempa WHERE tanggal_wib <> CAST(waktu_utc AS DATE)")[0]
    assert n == 0 and beda > 0, "tanggal_wib belum memakai jam Indonesia. Gempa jam 23.00 UTC sudah masuk hari berikutnya di WIB."


def jarak_masuk_akal():
    n, jauh = satu("SELECT count(*), max(jarak_km) FROM marts.mart_lokasi_perlu_dicek")
    assert n > 0 and jauh <= 300, f"{n} baris dengan jarak terjauh {jauh}. Aturannya paling jauh 300 km."
    lolos = satu("SELECT count(*) FROM marts.mart_lokasi_perlu_dicek WHERE magnitudo < 6 AND jarak_km > 100")[0]
    assert lolos == 0, f"{lolos} gempa di bawah M6 berjarak lebih dari 100 km ikut masuk."


def dua_sumber_dicocokkan():
    n, pasangan, lama = satu("SELECT count(*), count(gempa_id), max(selisih_detik) FROM marts.mart_banding_sumber")
    bmkg = satu("SELECT count(*) FROM raw_gempa.bmkg")[0]
    assert n == bmkg, f"BMKG punya {bmkg} gempa, tabel bandingannya {n} baris. Yang tidak punya pasangan tetap ditampilkan."
    assert pasangan > 0 and lama <= 60, "Belum ada gempa yang cocok, atau selisih waktunya lebih dari 60 detik."


def laporan_ada():
    f = AKAR / "laporan" / "LAPORAN.md"
    isi = f.read_text(encoding="utf-8") if f.exists() else ""
    assert "BMKG" in isi and "U.S. Geological Survey" in isi, "laporan/LAPORAN.md belum ada atau belum menyebut kedua sumbernya."
    assert "bukan peringatan dini" in isi, "Laporan perlu menulis bahwa ini bukan peringatan dini."


CEK = [ingest_dua_kali_tidak_dobel, revisi_masuk_dan_riwayat_tersimpan, satu_baris_per_gempa, tanggal_memakai_wib,
       jarak_masuk_akal, dua_sumber_dicocokkan, laporan_ada]


def main():
    lulus = 0
    for c in CEK:
        nama = c.__name__.replace("_", " ")
        try:
            c()
            lulus += 1
            print(f"LULUS  {nama}")
        except AssertionError as e:
            print(f"BELUM  {nama}\n       {e}")
        except duckdb.Error as e:
            print(f"BELUM  {nama}\n       {str(e).splitlines()[0]}")
    print(f"\n{lulus} dari {len(CEK)} cek lulus.")
    return lulus == len(CEK)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
