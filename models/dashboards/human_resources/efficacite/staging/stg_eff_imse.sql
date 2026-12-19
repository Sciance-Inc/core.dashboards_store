{#
Dashboards Store - Helping students, one dashboard at a time.
Copyright (C) 2023  Sciance Inc.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as
published by the Free Software Foundation, either version 3 of the
License, or any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
#}
select
    mapping.lieu_jumele,
    indices.annee,
    'IMSE' as type_indice,
    max(indices.rang_imse) as cohort_difficulty_score
from {{ ref("fact_indices_defavorisation") }} as indices
inner join
    {{ ref("eff_ecole_gpi_to_lieu_jumele") }} as mapping
    on mapping.ecole_gpi = indices.eco
where indices.diffusion = 'OUI'
group by mapping.lieu_jumele, indices.annee
