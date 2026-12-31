"""Tes ingest dengan data kecil buatan sendiri. Tidak butuh internet."""
import json
import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ingest"))
import ambil_bmkg as bmkg  # noqa: E402
import ambil_usgs as usgs  # noqa: E402


def gempa(id_, mag, updated):
    return {"id": id_, "type": "Feature", "properties": {"mag": mag, "time": 1798717024620, "updated": updated, "type": "earthquake", "place": "x"},
            "geometry": {"type": "Point", "coordinates": [120.0, -5.0, 10.0]}}


def berkas(jalur, isi):
    jalur.write_text(json.dumps({"features": isi}))
    return jalur


def baca(g, sql):
    con = duckdb.connect(str(g), read_only=True)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


MAG = "SELECT id, (isi->>'$.properties.mag')::DOUBLE FROM raw_gempa.usgs ORDER BY id"


def test_muat_dua_kali_tidak_dobel(tmp_path):
    g, f = tmp_path / "g.duckdb", berkas(tmp_path / "a.json", [gempa("a", 5.0, 100), gempa("b", 5.5, 100)])
    assert usgs.jalan(g, f) == (2, 0)
    assert usgs.jalan(g, f) == (0, 0)
    assert len(baca(g, MAG)) == 2


def test_revisi_menggantikan_dan_versi_lama_tersimpan(tmp_path):
    g = tmp_path / "g.duckdb"
    usgs.jalan(g, berkas(tmp_path / "a.json", [gempa("a", 6.8, 100)]))
    assert usgs.jalan(g, berkas(tmp_path / "b.json", [gempa("a", 6.0, 200)])) == (0, 1)
    assert baca(g, MAG) == [("a", 6.0)]
    assert len(baca(g, "SELECT * FROM raw_gempa.usgs_versi")) == 2


def test_versi_lama_tidak_menimpa_yang_baru(tmp_path):
    g = tmp_path / "g.duckdb"
    usgs.jalan(g, berkas(tmp_path / "b.json", [gempa("a", 6.0, 200)]))
    usgs.jalan(g, berkas(tmp_path / "a.json", [gempa("a", 6.8, 100)]))
    assert baca(g, MAG) == [("a", 6.0)]


def test_muatan_kedua_hanya_meminta_yang_berubah(tmp_path, monkeypatch):
    g, diminta = tmp_path / "g.duckdb", []
    usgs.jalan(g, berkas(tmp_path / "a.json", [gempa("a", 5.0, 1798717024620)]))
    monkeypatch.setattr(usgs, "panggil", lambda p: diminta.append(p) or [])
    usgs.jalan(g)
    assert len(diminta) == 1 and diminta[0]["updatedafter"] == "2026-12-31T10:37:04"  # satu jam sebelum watermark


def test_bmkg_arsip_harian_digabung_tanpa_dobel(tmp_path):
    def hari(nama, waktu):
        isi = [{"DateTime": w, "Coordinates": "-5,120", "Magnitude": "5.1", "Kedalaman": "10 km", "Wilayah": "x"} for w in waktu]
        (tmp_path / nama).write_text(json.dumps({"Infogempa": {"gempa": isi}}))
    hari("2026-12-30.json", ["2026-12-29T01:00:00+00:00", "2026-12-30T01:00:00+00:00"])
    hari("2026-12-31.json", ["2026-12-30T01:00:00+00:00", "2026-12-31T01:00:00+00:00"])
    assert bmkg.muat(tmp_path / "g.duckdb", tmp_path) == 3


def test_bentuk_bmkg_berubah_arsip_tidak_ditulis(tmp_path, monkeypatch):
    class Respons:
        def raise_for_status(self): pass
        def json(self): return {"pesan": "pindah alamat"}
    monkeypatch.setattr(bmkg.requests, "get", lambda *a, **k: Respons())
    with pytest.raises(KeyError):
        bmkg.unduh(tmp_path / "arsip", coba=1)
    assert not (tmp_path / "arsip").exists()
