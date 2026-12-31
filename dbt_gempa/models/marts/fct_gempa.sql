-- Grain: satu baris per gempa, memakai versi terakhir dari USGS.
select
    *,
    cast(waktu_wib as date) as tanggal_wib,
    date_diff('day', waktu_utc, diubah_utc) as hari_sampai_revisi_terakhir
from {{ ref('stg_usgs__gempa') }}
