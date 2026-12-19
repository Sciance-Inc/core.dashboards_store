# Human Resources Backbones

## Primary Identifiers

Use current repo names:

- employee: `matr`;
- employment/job reference: `ref_empl`;
- job group/code: `corp_empl`;
- employment status: `etat_empl` or source `etat`;
- engagement status: `stat_eng`;
- workplace: `lieu_trav`;
- school year: `school_year` or `annee`;
- payment period/date fields: `date_eff`, `date_fin`, `date_fin_paiement`, `date_paie`.

## Source Interfaces

Start with PAIE interfaces only for source lineage:

- `models/interfaces/paie/i_pai_dos.sql`: employee identity, birth date, dossier status, last pay date.
- `models/interfaces/paie/i_pai_hemp.sql`: employment history with `matr`, `ref_empl`, `corp_empl`, `etat`, `stat_eng`, `lieu_trav`, dates.
- `models/interfaces/paie/i_pai_dos_empl.sql`: current/main job and remuneration fields.
- `models/interfaces/paie/i_pai_hchq_pmnt.sql`: payment lines, amounts, dates, provenance and payment modes.

Prefer mart tables once they expose the needed grain.

## Required HR Seeds

The HR mart depends on seed contracts:

- `seeds/marts/human_resources/schema.yml`
- `etat_empl`: active, retired, leave, long-term leave, validity.
- `stat_eng`: regular engagement and validity.

These are CSS-customizable business rules. Downstream active/retired/leave filters should come from these seeds/dimensions, not hard-coded status lists.

## Reusable HR Tables

Important mart tables:

- `models/marts/human_resources/dimensions/dim_employees.sql`: static employee fields keyed by `matr`.
- `models/marts/human_resources/staging/activity/stg_activity_history.sql`: consolidated employment periods.
- `models/marts/human_resources/features/activity/fact_activity_yearly.sql`: active yearly employment records and main-job flags.
- `models/marts/human_resources/features/activity/fact_activity_current.sql`: current activity.
- `models/marts/human_resources/features/retirement/fact_retirement.sql`: retired employees.
- `models/marts/human_resources/features/retirement/fact_retirement_forecasts.sql`: retirement forecasts.

Mappers:

- `models/marts/human_resources/dimensions/mappers/dim_mapper_job_group.sql`
- `models/marts/human_resources/dimensions/mappers/dim_mapper_workplace.sql`
- `models/dashboards/human_resources/efficacite/dimensions/dim_mapper_lieu_jumele.sql`

Join mappers late unless the table's purpose is the mapper itself.

## Retirement Pattern

Dashboard:

- `models/dashboards/human_resources/retirement/**`

Pattern:

- facts come from HR marts;
- report tables share a `filter_key` across `genre`, `job_group_category`, `lieu_trav`, `stat_eng`, and `etat`;
- `rtmrt_report_filters.sql` unions active and retirement filters and joins friendly names late.

Use Hugo Juhel's retirement models as a reference for sharing filter keys across HR reports and joining display labels late.

## Efficacite Pattern

Dashboard:

- `models/dashboards/human_resources/efficacite/**`
- `seeds/dashboards/human_resources/efficacite/schema.yml`

This area is configuration-heavy. Inspect seeds before facts:

- employment category mappings;
- personalized categories;
- reporting configuration;
- coefficients;
- GPI/Paie mapping.

Important join axis:

- `lieu_jumele + annee`

Typical flow:

1. Map student/school side to `lieu_jumele`.
2. Map payment side to `lieu_jumele`.
3. Join configured comparable/perimeter tables.
4. Filter with `inner join` or explicit flags based on configured comparability.
5. Publish `filter_key = hash(annee, lieu_jumele)` for reports.

Do not replace these configuration joins with hard-coded school or payment-code lists.
