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
{% test montants_paiements_conserves(model, compare_model) %}
    with
        montants as (
            select annee, cast(total_mnt_brut as decimal(38, 10)) as montant
            from {{ model }}
            union all
            select
                year(date_cheq_paiement)
                - case when month(date_cheq_paiement) <= 6 then 1 else 0 end as annee,
                - cast(total_mnt_brut as decimal(38, 10)) as montant
            from {{ compare_model }}
        )
    select annee
    from montants
    group by annee
    having abs(sum(montant)) >= 0.005
{% endtest %}
