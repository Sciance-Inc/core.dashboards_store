# Reference Dashboards

The reference style comes from three dashboards:

- `reporting/human_resources/retirement/retirement.pbit`
- `reporting/educ_serv/absenteeism/abseenteism.pbit`
- `reporting/educ_serv/chronic_absenteeism/chronic_absenteism.pbit`

These dashboards are strong examples because their Power BI artifacts are backed by SQL-ready `pbi_tables`, explicit filter hubs, stamper cards, and a limited number of focused pages.

## Retirement

Source paths:

- SQL: `models/dashboards/human_resources/retirement/pbi_tables/**`
- Docs: `tooling/docs/content/{fr,en}/3.using/4.dashboards/2. hr/3.retirement.md`
- PBIT: `reporting/human_resources/retirement/retirement.pbit`

Observed pages:

- `Volumetrie depart a la retraite`: historic retiree volume, line chart by year, KPI average retirees per year, KPI current-year retirees.
- `Nature departs retraite`: repeated blocks of KPI plus column chart by job group, engagement status, workplace, and employment status.
- `Age au depart a la retraite`: retirement age histogram, average retirement age, survival curve, instantaneous retirement/death-rate curve.
- `Prevision retraites`: active employee age, forecast vs observed retirees, cumulative forecast, forecast by job group.

Data model pattern:

- `report_retirement_age` and `report_employees_age` carry a shared `filter_key`.
- `report_filters` exists because retirement age and active employee age have incompatible grains.
- `report_survival_curve` is mostly statistical reference data and is not expected to respond to every slicer.
- `report_retiring_forecasts` is a forecast table with local page filters rather than the same global year filter.

Use this dashboard when designing HR dashboards, forecast pages, survival/statistical pages, or repeated breakdown sections.

## Absenteeism

Source paths:

- SQL: `models/dashboards/educ_serv/absenteeism/**`
- Mart inputs: `models/marts/educ_serv/features/absences/**`
- Docs: `tooling/docs/content/{fr,en}/3.using/4.dashboards/3.educ-serv/8.absenteeism.md`
- PBIT: `reporting/educ_serv/absenteeism/abseenteism.pbit`

Observed pages:

- `Taux d'absenteisme journalier`: daily absence rate vs CSS comparison, school KPI, absence-kind distribution.
- `Taux d'absenteisme par etape`: absence rate by etape vs CSS comparison.
- `Calculateur de taux d'absence`: weighted rate over a selected date range.
- `Absences de longue duree`: detail table for long absence sequences.

Data model pattern:

- `filters` imports `report_filters` and connects most report tables by `filter_key`.
- `daily_absences_rate`, `daily_absences_kind_distribution`, and `etape_absences_rate` are SQL-prepared tables.
- `weighted_absence_rate` is a DAX measure because it depends on the selected visual context and weights by `n_students_daily`.
- `bris_service` is a useful detail-table pattern, but the inspected PBIT lacks a `filter_key` relationship to `filters`. For new dashboards, avoid that disconnected shape unless intentionally documented.

Use this dashboard when designing daily metrics, school vs CSS comparisons, calculator pages, and operational listings.

## Chronic Absenteeism

Source paths:

- SQL: `models/dashboards/educ_serv/chronic_absenteeism/pbi_tables/**`
- Docs: `tooling/docs/content/{fr,en}/3.using/4.dashboards/3.educ-serv/4.chronic_absenteeism.md`
- PBIT: `reporting/educ_serv/chronic_absenteeism/chronic_absenteism.pbit`

Observed pages:

- `Etat de l'absenteisme chronique`: high-level KPIs and trend lines.
- `Nature de l'absenteisme`: distributions of number of absences and sequence lengths.
- `Concentration absences`: Lorenz/concentration curve by absence brackets.
- `liste des eleves`: detailed student listing with fiche, school, date, duration, and reason.

Data model pattern:

- `filters` imports `report_absences_filters`.
- `high_level_metrics`, `absences_distributions`, `absences_concentration`, and `absences_listing` all relate to `filters` by `filter_key`.
- Brackets are configured through an overridable seed, then applied in SQL.
- The dashboard is a good reference for a complete filter hub because the listing table is also related to the same slicers.

Use this dashboard when designing population-level metrics, distributions, concentration curves, detail tables, and seed-driven business brackets.

## Target Convention

For a new dashboard, combine the strongest current patterns:

- Four pages or fewer at first.
- 1500px-wide canvas for new reports.
- Import-mode PBIT with SQL-prepared tables.
- Central `filters` or `report_filters` table with `filter_key`.
- Every slicer-responsive visual table carries `filter_key`.
- Stamper card on every page and filtered to the current `dashboard_name`.
- Heavy metric logic in SQL, not DAX.
- DAX only for context-sensitive presentation measures.
- Business rules encoded through overridable seeds/adapters, then consumed through joins.
- Friendly dimensions joined late, preferably in facts or dashboard filter tables rather than staging.

## Divergences To Handle Deliberately

- `absenteeism` uses a 1340px canvas and lower slicer row around `y=291`; `retirement` and `chronic_absenteeism` use a 1500px canvas and are the stronger target for new dashboard width.
- `absenteeism` has a detail table that appears disconnected from `filters`; new dashboards should usually avoid this by carrying `filter_key`.
- Some copied retirement pages contain stale stamper filters from another dashboard; always audit copied cards.
- Naming is mostly `report_*`, but retirement has a forecast table whose physical table name remains prefixed. Prefer explicit `config(alias="report_*")` for new report tables unless there is a deliberate compatibility reason.
