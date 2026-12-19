# Canonical Examples

## High-Value Examples

Use Hugo Juhel's work on these models as a reference for naming, SQL structure, physical aliases and grain tests. Check the current dashboard contract before adapting an example.

- Absenteeism:
  - `models/dashboards/educ_serv/absenteeism/staging/abstsm_stg_daily_students.sql`
  - `models/dashboards/educ_serv/absenteeism/staging/abstsm_stg_padding.sql`
  - `models/dashboards/educ_serv/absenteeism/pbi_tables/abstsm_report_filters.sql`
  - `models/dashboards/educ_serv/absenteeism/pbi_tables/schema.yml`
- Chronic absenteeism:
  - `models/dashboards/educ_serv/chronic_absenteeism/pbi_tables/cabstsm_report_filters.sql`
  - `models/dashboards/educ_serv/chronic_absenteeism/pbi_tables/cabstsm_report_high_level_metrics.sql`
  - `models/dashboards/educ_serv/chronic_absenteeism/pbi_tables/schema.yml`
- Retirement:
  - `models/marts/human_resources/staging/activity/stg_activity_history.sql`
  - `models/marts/human_resources/features/retirement/fact_retirement_forecasts.sql`
  - `models/dashboards/human_resources/retirement/pbi_tables/rtmrt_report_filters.sql`
  - `models/dashboards/human_resources/retirement/pbi_tables/schema.yml`
- Predictive aggregated:
  - `models/dashboards/educ_serv/predictive_view_aggregated/pbi_tables/prdctv_vw_report_filters.sql`
  - `models/dashboards/educ_serv/predictive_view_aggregated/pbi_tables/prdctv_vw_report_aggregated_metrics.sql`
  - `models/dashboards/educ_serv/predictive_view_aggregated/pbi_tables/prdctv_vw_report_shap_schools_scores.sql`
  - `models/dashboards/educ_serv/predictive_view_aggregated/pbi_tables/schema.yml`
- Dim mappers:
  - `models/marts/educ_serv/dimensions/dim_mapper_schools.sql`
  - `models/marts/human_resources/dimensions/mappers/dim_mapper_job_group.sql`
  - `models/marts/human_resources/dimensions/mappers/dim_mapper_workplace.sql`

## Known Stale or Conflicting Docs

Do not blindly follow these stale details:

- `tooling/docs/content/{fr,en}/4.contributing/2.conventions/1.getting-started.md` lists old prefix conventions such as `target_` and `rprt_`; current code uses `i_*` and dashboard-prefixed `*_report_*` files with `alias="report_*"`.
- Some docs use older names such as `core.data.store`, `cssXX.data.store`, or `education_services`; current paths use `core.dashboards_store`, `cssXX.dashboards_store`, and `educ_serv`.
- Some reporting `.pbit` filenames have typos. The dashboard folder is the stable bijection, not necessarily the exact `.pbit` basename.
