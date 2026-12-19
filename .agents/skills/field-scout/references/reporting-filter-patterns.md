# Reporting Filter Patterns

## Core Rule

Power BI-facing tables often use a central filter table. Use it to carry slicer-friendly labels, report dimensions, RLS hooks, and `filter_key`.

For dashboard folders, avoid putting friendly dimensions into every natural/report fact table only for filtering. Prefer the dashboard filter table when relationships through `filter_key` can carry the semantics.

Power BI is presentation-only for business logic. The report tables should already contain the heavy computations: aggregations, cubes, rollups, rates, comparisons, flags, and relationship keys.

## Common Shape

Filter tables usually:

- live under `models/dashboards/<domain>/<dashboard>/pbi_tables`;
- have a dashboard-prefixed dbt model name;
- use `config(alias="report_filters")` or a nearby variant such as `report_absences_filters`;
- generate `filter_key` with `dbt_utils.generate_surrogate_key(...)`;
- expose RLS hooks such as `id_eco`, `eco`, workplace, or other access dimensions.

## Examples

Absenteeism:

- `models/dashboards/educ_serv/absenteeism/pbi_tables/abstsm_report_filters.sql`
- alias: `report_filters`
- grain: `annee + school_friendly_name + event_kind`
- RLS hooks: `id_eco`, `eco`

Chronic absenteeism:

- `models/dashboards/educ_serv/chronic_absenteeism/pbi_tables/cabstsm_report_filters.sql`
- alias: `report_absences_filters`
- grain: `eco + school_year + population + event_kind`
- creates a full slicer space from schools, populations, and event kinds.

Predictive aggregated:

- `models/dashboards/educ_serv/predictive_view_aggregated/pbi_tables/prdctv_vw_report_filters.sql`
- alias: `report_filters`
- grain: `model + target + population + school`

Retirement:

- `models/dashboards/human_resources/retirement/pbi_tables/rtmrt_report_filters.sql`
- alias: `report_filters`
- combines active and retirement report dimensions.

Efficacite:

- `models/dashboards/human_resources/efficacite/pbi_tables/filtres/eff_report_filtres.sql`
- key axis: `annee + lieu_jumele`

## When No Filter Table Exists

Some older dashboards place filters directly in report tables or use primary keys between CSS/eco tables. Do not copy that pattern for new dashboard work unless it is the clear local convention for that dashboard family.

For new dashboards, prefer an explicit central filter table when:

- two or more report tables share slicers;
- friendly labels are needed for dashboard navigation;
- RLS hooks must be centralized;
- report tables have different grains.

## Key Discipline

The `filter_key` columns and order must be identical across related report tables. When adding a new report table:

1. Find the existing filter table.
2. Copy the exact `generate_surrogate_key` column list and order.
3. Add only the measures/details specific to the report table.
4. Update `schema.yml` with a `resolution` test that includes `filter_key` plus the report-specific grain.
