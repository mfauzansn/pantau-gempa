-- VERSI AWAL. Query-nya jalan, tapi periksa dua hal:
-- * tanggal di bawah ini tanggal di Greenwich. Gempa jam 23.00 UTC terjadi di hari yang mana menurut orang Indonesia?
-- * apakah satu gempa benar-benar satu baris?
select
    *,
    cast(waktu_utc as date) as tanggal_wib
from {{ ref('stg_usgs__gempa') }}
