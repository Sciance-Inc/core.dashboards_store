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
{% set cod_css = var("dashboards", {}).get("res_epreuves", {}).get("cod_css") %}

select
    eco.id_eco,
    eco.eco,
    meq.annee,
    meq.code_css,
    meq.eco_off,
    meq.ordre_ens,
    meq.diffusion,
    meq.imse,
    meq.rang_imse,
    meq.sfr,
    meq.rang_sfr,
    meq.nb_eleves
from {{ ref("indices_defavorisation_meq") }} as meq
inner join
    {{ ref("i_gpm_t_eco") }} as eco
    on eco.eco_off = meq.eco_off
    and eco.annee = meq.annee
{% if cod_css and cod_css not in ["replacemeplease", "<cssRegex>"] %}
    where meq.eco_off like {{ dbt.string_literal(dbt.escape_single_quotes(cod_css)) }}
{% endif %}
