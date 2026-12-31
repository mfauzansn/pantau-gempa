"""Tulis laporan/LAPORAN.md dan peta gempanya dari mart. GitHub menampilkan keduanya langsung, jadi tidak perlu hosting."""
import argparse
from datetime import timedelta
from pathlib import Path

import duckdb

FOLDER = Path(__file__).resolve().parent
BULAN = ["", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def angka(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def ribuan(n):
    return f"{n:,}".replace(",", ".")


def tgl(t):
    return f"{t.day} {BULAN[t.month]} {t.year}"


def peta(semua, baru, lokasi, judul):
    skala, geser_x, geser_y, atas = 17, 95, 6, 46
    x = lambda b: round((b - geser_x) * skala + 12, 1)  # noqa: E731
    y = lambda l: round((geser_y - l) * skala + atas, 1)  # noqa: E731
    lebar, tinggi = int(46 * skala + 24), int(17 * skala + atas + 40)
    titik = "".join(f"M{x(b)} {y(l)}h0" for l, b in semua)
    isi = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lebar} {tinggi}" font-family="system-ui, sans-serif" role="img">',
           f"<title>{judul}</title>", f'<rect width="{lebar}" height="{tinggi}" fill="#ffffff"/>',
           f'<text x="16" y="28" font-size="17" font-weight="600" fill="#1b2733">{judul}</text>',
           f'<path d="{titik}" stroke="#9db4c8" stroke-width="2.6" stroke-linecap="round" fill="none"/>']
    isi += [f'<circle cx="{x(b)}" cy="{y(l)}" r="{4 + 3 * (m - 4.5):.1f}" fill="#c0392b" fill-opacity="0.55" stroke="#ffffff" stroke-width="1"/>' for l, b, m in baru]
    terpakai = [(x(b) - 4, y(l) - 4, x(b) + 4, y(l) + 4) for _, l, b in lokasi]  # label juga tidak boleh menutupi titik lokasi
    for k, l, b in lokasi:
        px, py, w = x(b), y(l), 6.2 * len(k)
        # Coba kanan atas, kanan bawah, kanan, kiri atas, kiri bawah; ambil yang pertama tidak menabrak label lain atau tepi.
        for lx, ly in ((px + 6, py - 5), (px + 6, py + 13), (px + 6, py + 4), (px - 6 - w, py - 5), (px - 6 - w, py + 13)):
            kotak = (lx, ly - 10, lx + w, ly + 2)
            bebas = all(kotak[2] < t[0] or kotak[0] > t[2] or kotak[3] < t[1] or kotak[1] > t[3] for t in terpakai)
            if bebas and lx > 0 and lx + w < lebar:
                break
        terpakai.append(kotak)
        isi.append(f'<rect x="{px - 3:.1f}" y="{py - 3:.1f}" width="6" height="6" fill="#1b2733"/>'
                   f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="11" fill="#1b2733" stroke="#ffffff" stroke-width="3" paint-order="stroke">{k}</text>')
    isi.append(f'<text x="16" y="{tinggi - 14}" font-size="13" fill="#4a5a68">Abu-abu: gempa sejak 2020. Merah: 30 hari terakhir. Kotak hitam: lokasi yang dipantau.</text>')
    return "\n".join(isi + ["</svg>"])


def buat(gudang, folder=FOLDER):
    con = duckdb.connect(str(gudang), read_only=True)
    q = lambda s, p=(): con.execute(s, list(p)).fetchall()  # noqa: E731
    akhir, awal, n = q("SELECT max(tanggal_wib), min(tanggal_wib), count(*) FROM marts.fct_gempa")[0]
    batas = akhir - timedelta(days=30)
    semua = q("SELECT lintang, bujur FROM marts.fct_gempa WHERE tanggal_wib <= ?", [batas])
    baru = q("SELECT lintang, bujur, magnitudo FROM marts.fct_gempa WHERE tanggal_wib > ? ORDER BY magnitudo DESC", [batas])
    lokasi = q("SELECT kota, lintang, bujur FROM seeds.lokasi")
    cek = q("""SELECT tanggal_wib, waktu_wib, kota, magnitudo, jarak_km, kedalaman_km FROM marts.mart_lokasi_perlu_dicek
               WHERE tanggal_wib > ? ORDER BY waktu_wib DESC, jarak_km""", [batas])
    banding = q("""SELECT waktu_wib, wilayah, magnitudo_bmkg, magnitudo_usgs, selisih_magnitudo FROM marts.mart_banding_sumber
                   WHERE gempa_id IS NOT NULL ORDER BY abs(selisih_magnitudo) DESC, waktu_wib DESC""")
    sendiri = q("SELECT count(*) FROM marts.mart_banding_sumber WHERE gempa_id IS NULL")[0][0]
    hari = q("SELECT median(hari_sampai_revisi_terakhir) FROM marts.fct_gempa")[0][0]
    con.close()

    (folder / "peta.svg").write_text(peta(semua, baru, lokasi, "Gempa M4,5 ke atas di sekitar Indonesia"), encoding="utf-8")
    md = [f"# Pantauan gempa sampai {tgl(akhir)}", "",
          "> Ini latihan data, bukan peringatan dini. Untuk keselamatan, ikuti BMKG.", "",
          "![Peta gempa di sekitar Indonesia](peta.svg)", "",
          f"{ribuan(n)} gempa M4,5 ke atas sejak {tgl(awal)}, {len(baru)} di antaranya dalam 30 hari terakhir.", "",
          "## Lokasi yang perlu dihubungi, 30 hari terakhir", ""]
    if cek:
        md += ["| Waktu (WIB) | Lokasi | Magnitudo | Jarak | Kedalaman |", "|---|---|--:|--:|--:|"]
        md += [f"| {tgl(t)} {w:%H.%M} | {k} | {angka(m)} | {j:.0f} km | {d:.0f} km |" for t, w, k, m, j, d in cek]
    else:
        md += ["Tidak ada lokasi yang memenuhi aturan jarak."]
    md += ["", "## Gempa yang sama, dua angka", "",
           f"{len(banding)} gempa ada di BMKG dan USGS sekaligus, {sendiri} hanya di BMKG. Lima dengan selisih magnitudo terbesar:", "",
           "| Waktu (WIB) | Wilayah menurut BMKG | BMKG | USGS | Selisih |", "|---|---|--:|--:|--:|"]
    md += [f"| {tgl(w)} {w:%H.%M} | {r} | {angka(b)} | {angka(u)} | {angka(s)} |" for w, r, b, u, s in banding[:5]]
    md += ["", "Selisih seperti ini wajar: jaringan sensor dan jenis magnitudonya berbeda, dan angka awal sering diperbarui. "
           f"Di USGS, separuh gempa masih diubah {hari:.0f} hari atau lebih sesudah kejadian.", "",
           "Sumber: U.S. Geological Survey (data publik) dan BMKG (Badan Meteorologi, Klimatologi, dan Geofisika). Diolah."]
    (folder / "LAPORAN.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return akhir, len(cek)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--gudang", default="warehouse.duckdb")
    t, n = buat(a.parse_args().gudang)
    print(f"laporan/LAPORAN.md ditulis sampai {tgl(t)}, {n} baris lokasi")
