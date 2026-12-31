"""Tes ingest dengan data kecil buatan sendiri. Tidak butuh internet. Tambahkan tesmu di Tahap 2 dan 3."""
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ingest"))
import ambil_usgs as usgs  # noqa: E402


def gempa(id_, mag, updated):
    return {"id": id_, "properties": {"mag": mag, "time": 1798717024620, "updated": updated, "type": "earthquake", "place": "x"},
            "geometry": {"type": "Point", "coordinates": [120.0, -5.0, 10.0]}}


def test_muat_sekali(tmp_path):
    g = tmp_path / "g.duckdb"
    usgs.simpan(g, [gempa("a", 5.1, 100)])
    con = duckdb.connect(str(g), read_only=True)
    assert con.execute("SELECT id, isi->>'$.properties.mag' FROM raw_gempa.usgs").fetchall() == [("a", "5.1")]


# Tahap 2: muat dua kali tidak dobel; revisi menggantikan; versi lama tidak menimpa yang baru.
# Tahap 3: berkas BMKG dari dua hari digabung tanpa dobel.
