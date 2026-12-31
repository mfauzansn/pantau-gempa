-- Waktu dari USGS berupa milidetik UTC. Tanggal WIB dihitung di sini, sekali, supaya semua model memakai hari yang sama.
select
    id as gempa_id,
    epoch_ms(cast(isi ->> '$.properties.time' as bigint)) as waktu_utc,
    epoch_ms(cast(isi ->> '$.properties.time' as bigint)) + interval 7 hour as waktu_wib,
    epoch_ms(updated) as diubah_utc,
    cast(isi ->> '$.properties.mag' as double) as magnitudo,
    isi ->> '$.properties.magType' as jenis_magnitudo,
    isi ->> '$.properties.status' as status,
    isi ->> '$.properties.place' as tempat,
    cast(isi ->> '$.geometry.coordinates[0]' as double) as bujur,
    cast(isi ->> '$.geometry.coordinates[1]' as double) as lintang,
    cast(isi ->> '$.geometry.coordinates[2]' as double) as kedalaman_km
from {{ source('gempa', 'usgs') }}
where isi ->> '$.properties.type' = 'earthquake'
