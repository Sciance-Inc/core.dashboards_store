# Architecture and Placement

## Current Architecture

The repo is organized around three layers:

- `models/interfaces/<source>/i_*.sql`: source-facing adapters. Current code uses the `i_` prefix, not the older `target_` convention mentioned in stale docs.
- `models/marts/<mart>/{staging,features,dimensions}`: reusable data products. Put shared metrics, facts, dimensions, mappers, spines, and backbones here.
- `models/dashboards/<domain>/<dashboard>/{staging,features,dimensions,pbi_tables}`: dashboard-owned tables. `pbi_tables` are the Power BI contract.

Docs evidence:

- `tooling/docs/content/{fr,en}/3.using/3.configuration/1.architecture/1.overview.md` describes interfaces, marts, seeds/adapters, and reporting.
- `tooling/docs/content/{fr,en}/4.contributing/2.conventions/1.getting-started.md` describes the folder split, but its prefix table is partially stale.
- `dbt_project.yml` is authoritative for current schemas, tags, materializations, and stamper hooks.

## Placement Rules

Use this decision tree:

1. Does the table only expose raw external columns from a source system? Put it under `models/interfaces/<source>/i_*.sql`.
2. Does it encode business logic or a reusable entity/fact? Put it in a mart.
3. Is it a reusable student/employee/school/period backbone? Put it in mart `staging` or `dimensions`, not a dashboard.
4. Is it a dashboard-specific intermediate that would not be reused elsewhere? Put it under that dashboard's `staging`, `features`, or `dimensions`.
5. Is it consumed directly by Power BI? Put it under `pbi_tables`, alias it to a clean `report_*` name, and ensure the dashboard has a stamper post-hook.

## Interfaces

Current conventions:

- File names start with `i_`, for example `models/interfaces/gpi/i_gpm_e_ele.sql`, `models/interfaces/paie/i_pai_dos.sql`, and `models/interfaces/prodrome/i_core_models_reporting_probabilities.sql`.
- Interfaces are `ephemeral` by default in `dbt_project.yml`.
- Exceptions are explicit for heavy PAIE tables: `i_pai_hchq`, `i_pai_hchq_pmnt`, and `i_pai_hchq_ded` are materialized as tables.
- Keep interfaces thin: select required fields, rename them to repo naming, filter only technical/noise rows when unavoidable.
- Use `{{ var("database_gpi") }}`, `{{ var("database_paie") }}`, `{{ var("database_jade") }}`, or `{{ var("database_prodrome") }}` for external databases.

The old docs mention `target_` as an interface prefix. Treat that as stale. Current files use `i_*`.

## Marts

The main marts are:

- `models/marts/educ_serv`
- `models/marts/human_resources`

The mart split is practical, not purely dimensional:

- `staging`: standardization, population adapters, sequence/backbone tables, padding, raw-to-reusable transforms. Keep these on identifiers and avoid display/friendly dimensions here.
- `features`: fact-like OBT tables at useful grains, for example yearly student, absences daily, activity yearly, retirement forecasts. This is usually the earliest mart layer where friendly dimensions may be joined when a reusable fact needs them.
- `dimensions`: mappers and friendly-name tables, for example `dim_mapper_schools`, `dim_eleve`, `dim_mapper_job_group`.

This repo is not trying to enforce strict 3NF. It intentionally produces denormalized fact/reporting tables that replicate filter fields and join hooks for Power BI and RLS ergonomics.

Do not use that denormalization as a reason to hard-code CSS-specific business rules. Rules such as comparable schools, school groups, selected payment codes, status mappings, or population identification should be driven by seeds, adapters, or overrideable models.

## Reporting and Dashboard Tables

The dashboard layer is a semantic/reporting layer. If a table is useful to only one dashboard, keep it in that dashboard folder. If two dashboards want it, promote the reusable part to a mart.

Current dashboard examples:

- `models/dashboards/educ_serv/absenteeism/pbi_tables/abstsm_report_filters.sql`
- `models/dashboards/educ_serv/chronic_absenteeism/pbi_tables/cabstsm_report_filters.sql`
- `models/dashboards/educ_serv/predictive_view_aggregated/pbi_tables/prdctv_vw_report_filters.sql`
- `models/dashboards/human_resources/retirement/pbi_tables/rtmrt_report_filters.sql`

For Power BI:

- Prefer a central filter table when multiple report tables need synchronized slicers.
- Generate a `filter_key` with `dbt_utils.generate_surrogate_key(...)` from exactly the dimensions that synchronize the report.
- Replicate RLS hooks such as `id_eco`, `eco`, or workplace fields into the filter/report table when the report needs them.
- Put friendly dimensions and slicer labels in the central filter table when possible. Avoid adding them to every natural report table just for dashboard filtering.
- Precompute the heavy lifting in SQL: metrics, cubes, rollups, rates, comparisons, forecasts, and keys should be in `pbi_tables`, not deferred to Power BI/DAX.
- Keep output table names clean with `config(alias="report_*")`.

## Seeds and Adapters

Seeds and adapters are contracts between core and CSS repos:

- Seeds are CSV-backed configuration tables with definitions under `seeds/**/schema.yml`.
- Adapters are SQL contracts declared in `models/**/adapters.yml` and implemented/overridden in CSS repos.
- Prefer seeds over adapters for static business mappings. Use adapters when the rule is SQL-shaped or schoolboard-specific.
- Apply these contracts with explicit joins downstream. Use `inner join` for perimeter filters such as selected payment codes, comparable schools, selected models, active statuses, and student populations.

Important examples:

- `models/marts/educ_serv/adapters.yml`: mandatory population adapters with `code_perm`, `id_eco`, `annee`.
- `seeds/marts/human_resources/schema.yml`: required HR seeds `etat_empl` and `stat_eng`.
- `seeds/dashboards/educ_serv/predictive_view_aggregated/schema.yml`: dashboard seed `predictive_models_to_include`.
- `seeds/dashboards/educ_serv/chronic_absenteeism/schema.yml`: dashboard seed `repartition_brackets`.
- `seeds/dashboards/human_resources/efficacite/schema.yml`: school/workplace mapping, comparable-school configuration, coefficients, and employment categories.

## Core vs CSS Context

`macros/introspection/source_or_ref.sql` switches between sources and refs:

- In core, `vars.is_context_core: true`, so `source_or_ref` can read source definitions.
- In CSS repos, `is_context_core: false`, so the same contract resolves to local `ref(...)`.

When adding reusable contract tables, consider how they will be overridden from a CSS repo.
