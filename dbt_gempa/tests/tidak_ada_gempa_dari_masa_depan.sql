-- Menangkap salah zona waktu: kalau WIB dan UTC tertukar, gempa hari ini muncul di masa depan.
select gempa_id, waktu_utc from {{ ref('fct_gempa') }} where waktu_utc > (now() at time zone 'UTC') + interval 10 minute
