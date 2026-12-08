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
{{ config(alias="report_liste_corps_empl") }}

with
    periodes as (
        select
            corp_empl,
            date_deb,
            date_fin,
            row_number() over (
                partition by corp_empl order by date_deb desc, date_fin desc
            ) as rang
        from {{ ref("i_pai_periodes_corp_empl") }}
        where date_deb <= cast(getdate() as date)
    ),
    paiements as (select distinct corp_empl from {{ ref("i_pai_hchq_pmnt") }})

select
    m.job_group as corp_empl,
    m.job_group_description as descr_corp_empl,
    case
        when m.job_group_category = 'Autres'
        then 'Non catégorisé'
        else m.job_group_category
    end as categorie,
    cast(p.date_deb as date) as date_deb,
    cast(p.date_fin as date) as date_fin,
    case
        when pa.corp_empl is null then 'Sans paiement' else 'Avec paiement'
    end as statut_paie,
    case
        when p.corp_empl is null
        then 'Sans période'
        when p.date_fin < cast(getdate() as date)
        then 'Expiré'
        else 'En vigueur'
    end as statut_validite,
    case
        m.job_group_category
        when 'Direction'
        then 1
        when 'Professionnel(le)'
        then 2
        when 'Enseignant(e)'
        then 3
        when 'Soutien'
        then 4
        when 'Ressource matérielle'
        then 5
        else 6
    end as ordre_categorie
from {{ ref("dim_mapper_job_group") }} as m
left join periodes as p on m.job_group = p.corp_empl and p.rang = 1
left join paiements as pa on m.job_group = pa.corp_empl
where m.job_group not like '0%'
