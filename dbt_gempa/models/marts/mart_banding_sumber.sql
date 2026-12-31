-- Gempa yang sama menurut BMKG dan USGS. Tidak ada id bersama, jadi dicocokkan lewat waktu (selisih paling banyak 60 detik) dan
-- jarak (paling banyak 200 km). Satu gempa BMKG mendapat satu pasangan: yang waktunya paling dekat.
with calon as (
    select
        b.waktu_utc, b.waktu_wib, b.wilayah,
        b.magnitudo as magnitudo_bmkg, b.kedalaman_km as kedalaman_bmkg,
        u.gempa_id, u.magnitudo as magnitudo_usgs, u.kedalaman_km as kedalaman_usgs,
        abs(date_diff('second', b.waktu_utc, u.waktu_utc)) as selisih_detik,
        {{ jarak_km('b.lintang', 'b.bujur', 'u.lintang', 'u.bujur') }} as selisih_km
    from {{ ref('stg_bmkg__gempa') }} b
    left join {{ ref('stg_usgs__gempa') }} u
        on u.waktu_utc between b.waktu_utc - interval 60 second and b.waktu_utc + interval 60 second
       and {{ jarak_km('b.lintang', 'b.bujur', 'u.lintang', 'u.bujur') }} <= 200
)
select *, magnitudo_bmkg - magnitudo_usgs as selisih_magnitudo
from calon
qualify row_number() over (partition by waktu_utc, wilayah order by selisih_detik nulls last, selisih_km) = 1
