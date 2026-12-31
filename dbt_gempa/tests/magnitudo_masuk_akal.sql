-- Kotak pencarian kita M4,5 ke atas, dan gempa terbesar yang pernah tercatat di dunia M9,5.
select gempa_id, magnitudo from {{ ref('fct_gempa') }} where magnitudo not between 4 and 9.5
