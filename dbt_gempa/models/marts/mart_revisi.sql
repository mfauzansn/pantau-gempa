-- Gempa yang magnitudonya berubah di antara versi yang pernah kita simpan. Terisi seiring pipeline berjalan.
with versi as (
    select
        id as gempa_id, updated,
        cast(isi ->> '$.properties.mag' as double) as magnitudo,
        first_value(cast(isi ->> '$.properties.mag' as double)) over w as magnitudo_awal,
        row_number() over (partition by id order by updated desc) as dari_akhir,
        count(*) over (partition by id) as jumlah_versi
    from {{ source('gempa', 'usgs_versi') }}
    window w as (partition by id order by updated)
)
select gempa_id, magnitudo_awal, magnitudo as magnitudo_akhir, magnitudo - magnitudo_awal as perubahan, jumlah_versi
from versi
where dari_akhir = 1 and jumlah_versi > 1
