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
{% test proportions_emploi_valides(model) %}
    with
        periodes as (
            select
                matricule,
                ref_empl,
                corp_empl,
                valid_from,
                valid_until,
                count(*) as lieux,
                count(distinct lieu_jumele) as lieux_distincts,
                count(proportion) as parts,
                min(proportion) as minimum,
                sum(proportion) as total,
                lead(valid_from) over (
                    partition by matricule, ref_empl, corp_empl
                    order by valid_from, valid_until
                ) as debut_suivant
            from {{ model }}
            group by matricule, ref_empl, corp_empl, valid_from, valid_until
        )
    select *
    from periodes
    where
        valid_from is null
        or valid_until is null
        or valid_from >= valid_until
        or valid_until > debut_suivant
        or lieux <> lieux_distincts
        or parts <> lieux
        or minimum <= 0
        or abs(total - 1.0) > 0.000000001
{% endtest %}
