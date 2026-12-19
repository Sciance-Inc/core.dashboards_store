# SQL Style and Performance

## Baseline Examples

Follow Hugo Juhel's SQL style when organizing the configuration block, CTEs and final projection. The following models illustrate these conventions.

- `models/dashboards/educ_serv/absenteeism/staging/abstsm_stg_daily_students.sql`
- `models/dashboards/educ_serv/absenteeism/staging/abstsm_stg_padding.sql`
- `models/dashboards/educ_serv/absenteeism/pbi_tables/abstsm_report_daily_absences_rate.sql`
- `models/dashboards/educ_serv/chronic_absenteeism/pbi_tables/cabstsm_report_filters.sql`
- `models/dashboards/human_resources/retirement/pbi_tables/rtmrt_report_filters.sql`
- `models/marts/human_resources/staging/activity/stg_activity_history.sql`
- `models/marts/human_resources/features/retirement/fact_retirement_forecasts.sql`
- `models/marts/educ_serv/dimensions/dim_mapper_schools.sql`

## File Shape

Use this sequence for SQL models:

1. AGPL Jinja comment header from `tooling/licence/sql-header.txt`.
2. A short Jinja block comment explaining the table purpose and any non-obvious algorithm.
3. `{{ config(...) }}` for materialization, alias, incremental strategy, indexes, or post-hooks.
4. CTE pipeline.
5. Final `select` with the public column order.

Do not use apostrophes in SQL file header cartouches or leading Jinja block comments. This includes French contractions; use apostrophe-free wording even if the French is imperfect, because apostrophes can break Jinja parsing.

## Naming

- Use snake_case.
- Interface files: `i_<source_table>.sql`.
- Mart staging: `stg_*`.
- Mart facts/features: `fact_*`.
- Mart dimensions/mappers: `dim_*`, often `dim_mapper_*`.
- Dashboard files: prefix with a short dashboard code to avoid dbt name collisions, for example `abstsm_`, `cabstsm_`, `prdctv_vw_`, `rtmrt_`.
- Dashboard output names: use `config(alias="report_*")` or `config(alias="stg_*")` when the file prefix exists only for dbt uniqueness.

## CTE Style

The preferred style is a readable pipeline of small CTEs:

- `source` / `base`: raw fields and first filters.
- Domain CTEs such as `metadata`, `padding`, `cohorts`, `risks`, `summarized`, `normalized`, `aggregated`.
- One CTE per grain change or algorithmic step.
- Keep join conditions near the join.
- Keep final select simple.

Use comments before CTEs when the next step changes grain, creates a backbone, applies a patch, or handles a Power BI constraint.

## Window Functions

Window functions are normal and preferred for sequence, continuity, deduplication, backfill, and running totals:

- `row_number()` for latest row selection and deterministic per-grain selection.
- `lag()` / `lead()` for continuity and date ranges.
- running `sum(...) over (...)` for cumulative totals or partition identifiers.
- `max(...) over (...)` for backfill once a partition id is computed.
- `dense_rank()` plus `max()` as a workaround when count distinct is not allowed in a window context.

Always align window partitions with the documented grain and the `resolution` test.

## Backbones, Padding, and OBT

The repo often builds small reusable backbones before aggregating:

- `models/marts/educ_serv/staging/spine.sql` maps population rows to `fiche`, `id_eco`, `annee`, `eco`, and `seqid`.
- `abstsm_stg_daily_students.sql` computes a daily active-student backbone.
- `abstsm_stg_padding.sql` creates calendar/event-kind padding before rates are computed.
- `rtmrt_report_filters.sql` creates a filter table because Power BI cannot cleanly relate two report tables with different grains.

Do not normalize away these repeated fields if they are needed for Power BI, RLS, or slicers. This repo intentionally replicates filter dimensions in reporting tables.

## Join Friendly Dimensions Late

Friendly dimensions and display mappers should be joined late:

- Avoid joining `dim_mapper_*`, `dim_ecole`, `dim_mapper_schools`, school friendly names, or other display labels in `stg_*` tables.
- Keep staging tables narrow and keyed by technical/natural identifiers such as `id_eco`, `eco`, `fiche`, `code_perm`, `matr`, `ref_empl`, `annee`, and `school_year`.
- In marts, add friendly dimensions in `fact_*` or reusable `dim_*` tables when the fact is the first reusable business surface that needs the label.
- In dashboard folders, prefer placing friendly dimensions, slicer fields, and RLS label hooks in `report_filters` or the dashboard's equivalent central filter table.
- Avoid duplicating friendly labels in every natural report table when a `filter_key` relationship can carry the slicer/filter semantics.

Exceptions must be justified by a direct consumer need, such as a standalone listing table that has no central filter relationship.

## Indexes and Materialization

Use `core_dashboards_store.create_clustered_index` and `create_nonclustered_index` through `post_hook` for tables that are large, joined often, or reused:

- Cluster on the table grain or dominant lookup: for example `["id_eco", "grille", "date_evenement"]`, `["fiche", "id_eco"]`, `["matr", "school_year", "ref_empl"]`.
- Add nonclustered indexes for common lookup fields such as `date_evenement`, `fiche`, `code_perm`, or friendly names.
- Prefer table materialization unless a nearby canonical model uses incremental for the same reason.
- For incremental delete+insert patterns, keep the `unique_key` aligned with the delete grain and document why only current-year data refreshes.

## Filters and Keys

Use `dbt_utils.generate_surrogate_key(...)` for report-level `filter_key`.

Rules:

- The columns hashed must match the slicer grain.
- The same columns, in the same order, must be used across all report tables that join through the filter table.
- Include RLS hooks in the central filter table when RLS is applied through filters.
- Prefer explicit friendly labels at the reporting layer, not buried inside raw marts.
- In dashboards, prefer putting slicer-friendly labels and folder/report filter dimensions in the filter table rather than in each natural fact table.

## Power BI Boundary

Power BI should not be the computation engine. Treat `.pbit` files as presentation artifacts and keep business logic in SQL/dbt.

For `pbi_tables`, precompute:

- metrics and KPIs;
- rates and weighted rates;
- comparisons to CSS/school/group baselines;
- cubes and rollups;
- forecast outputs and running totals;
- flags and category labels needed by visuals;
- `filter_key` and relationship keys.

Good examples:

- `abstsm_report_daily_absences_rate.sql` computes weighted absence rates and CSS/school comparisons before Power BI.
- `prdctv_vw_report_aggregated_metrics.sql` computes risk-level counts and proportions before Power BI.
- `rtmrt_report_retiring_forecasts.sql` computes observed/forecast retirement series in SQL.
- chronic absenteeism report tables compute distributions, concentration, and high-level metrics in SQL.

Use SQL `group by cube`, `rollup`, CTE aggregations, and window functions where needed. Only leave presentation formatting and simple display behavior to Power BI.
