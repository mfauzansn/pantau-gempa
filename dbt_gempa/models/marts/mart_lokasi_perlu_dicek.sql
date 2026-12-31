-- Grain: satu baris per lokasi dan gempa yang memenuhi aturan jarak di dbt_project.yml.
with pasangan as (
    select
        g.gempa_id, g.waktu_wib, g.tanggal_wib, g.magnitudo, g.kedalaman_km, g.tempat,
        l.lokasi_id, l.kota,
        {{ jarak_km('g.lintang', 'g.bujur', 'l.lintang', 'l.bujur') }} as jarak_km
    from {{ ref('fct_gempa') }} g
    cross join {{ ref('lokasi') }} l
    where g.magnitudo >= 5
)
select *
from pasangan
where jarak_km <= {{ var('dekat_km') }}
   or (magnitudo >= 6 and jarak_km <= {{ var('jauh_km') }})
