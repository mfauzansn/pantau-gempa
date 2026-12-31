select
    cast(waktu as timestamptz) at time zone 'UTC' as waktu_utc,
    cast(waktu as timestamptz) at time zone 'UTC' + interval 7 hour as waktu_wib,
    cast(split_part(koordinat, ',', 1) as double) as lintang,
    cast(split_part(koordinat, ',', 2) as double) as bujur,
    cast(isi ->> '$.Magnitude' as double) as magnitudo,
    cast(regexp_extract(isi ->> '$.Kedalaman', '([0-9.]+)', 1) as double) as kedalaman_km,
    isi ->> '$.Wilayah' as wilayah
from {{ source('gempa', 'bmkg') }}
