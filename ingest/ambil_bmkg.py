"""Tahap 3: ambil 15 gempa M5,0+ terkini dari BMKG. Fungsi unduh dan muat belum ditulis.

BMKG hanya menampilkan 15 gempa terakhir. Yang sudah tergeser tidak bisa diambil lagi, jadi simpan respons mentahnya dulu
sebagai satu berkas per hari di data/bmkg/, baru muat semua berkas di folder itu ke raw_gempa.bmkg.

Kolom raw_gempa.bmkg yang dipakai model staging: waktu (DateTime), koordinat (Coordinates), isi (JSON satu gempa).
Belum ada id dari BMKG, jadi kuncinya kamu yang tentukan.

Sumber: BMKG, https://data.bmkg.go.id. Batasnya 60 permintaan per menit per IP, dan BMKG wajib ditulis sebagai sumber.
"""
import argparse
from pathlib import Path

URL = "https://www.bmkg.go.id/publik/gempa/m5"


def unduh(folder):
    raise SystemExit("Tahap 3: fungsi unduh() di ingest/ambil_bmkg.py belum ditulis.")


def muat(gudang, folder):
    raise SystemExit("Tahap 3: fungsi muat() di ingest/ambil_bmkg.py belum ditulis.")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--gudang", default="warehouse.duckdb")
    a.add_argument("--folder", default="data/bmkg")
    a.add_argument("--tanpa-unduh", action="store_true")
    arg = a.parse_args()
    if not arg.tanpa_unduh:
        unduh(Path(arg.folder))
    print(f"BMKG: {muat(arg.gudang, arg.folder)} gempa tersimpan")
