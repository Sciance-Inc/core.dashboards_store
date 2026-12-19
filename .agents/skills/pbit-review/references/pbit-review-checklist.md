# PBIT Review Checklist

Apply these conventions to new dashboards, binary edits and dbt changes affecting a report. Record evidence or “unverified” per affected area. Compare existing dashboards against their own baseline before proposing any rename.

## Required references

- [Naming, licence and sqlfmt](../../dbt-model/references/model-conventions.md) and [dashboard prefixes](../../dbt-model/references/dashboard-prefixes.yml)
- [SQL imports and relationships](data-model-and-connections.md), [stamper and RLS](stamper-and-rls.md)
- [Layout conventions](layout-and-visuals.md), [reference dashboards](reference-dashboards.md)
- [Gabarit contract](../../pbit-edit/references/gabarit-contract.md) and [Python checks and Desktop validation](../../pbit-edit/references/validation-checklist.md)

## SQL to Power BI contract

- Trace each imported table to a selected node in the consuming dbt manifest. Record the dbt name, grain, physical schema, alias, Power Query source and report columns. For example, `abstsm_report_filters` resolves to `<prefix>_dashboard_absenteeism.report_filters`. Check the M expression even when the displayed table has a different name.
- Verify that the SQL filename, `ref()`, local `schema.yml` key and CSS override use the same prefixed name. Check the physical alias in the SQL cartouche, schema and tags in `dbt_project.yml`, the exact AGPL header and sqlfmt. Flag missing grain tests, ambiguous joins and affected downstream reports.
- Review changed columns in relationships, sort-by columns, measures, drillthrough, filters, tooltips, calculated tables and bookmarks. Compare active cardinality, filter direction and uniqueness of the dimension key.

## Pages and interaction

- Start new pages at the reference width of 1500 px, preserving the established canvas when extending a report. Keep full-width navigation, a clear title, aligned global slicers, a visible freshness card, grouped metrics with units and denominators, and the branded footer. Check clipping, contrast, keyboard order, labels and empty states in Desktop.
- Synchronize every global slicer across all consuming pages, including hidden instances. Keep section filters inside their frame. Test interaction overrides, drillthrough, tooltip context and bookmark resets.
- With multiple index scales, enforce one synchronized choice and a valid default. Preserve or reapply the chosen dimension after DAX `ALL` or `REMOVEFILTERS`. Test endpoints, a constant series, blanks and missing schools. Keep non-indexed payments and filters at their original grain.
- For Efficacité, use one school/year with ACP and IMSE. Switch on Efficacité, then visit Comparable and Trajectoire. Check that the selected score and color scale change while headcount, success rate and hours per pupil stay constant. Confirm the detail and tooltip pages inherit the selection.

## Artifact

- PBIT path is under `reporting/<domain>/<dashboard>/`.
- New PBIT started from `reporting/gabarit_tdb/gabarit.pbit`. Other dashboards are visual references only.
- Artifact is still a readable ZIP archive with `DataModelSchema` and `Report/Layout`.
- Theme/resources are consistent with the reference family.

## Data Imports

- All main report tables are import mode.
- Each Power BI table points to the intended SQL table.
- `Suffixe du schéma` equals `_dashboard_<dashboard>`.
- SQL tables are from `models/dashboards/<domain>/<dashboard>/pbi_tables`.
- `stamper` imports from `<prefix>_metadata.stamper`.
- Server, database, schema prefix, suffix, anonymization parameters are present and named consistently.
- Sensitive columns are handled through `Mode anonyme` / `Colonnes sensibles` when needed.

## SQL Boundary

- Heavy lifting is in SQL: metrics, rollups, cubes, padding, comparisons, forecasts, concentrations, and business-rule filtering.
- Power BI DAX is limited to presentation or selected-context aggregation.
- Business rules that may vary by CSS are encoded through overridable seeds/adapters/model overrides.
- Friendly dimensions are joined late, preferably in fact/report/filter tables rather than staging.

## Filter Hub

- There is a central `filters`, `report_filters`, or `report_<subject>_filters` table.
- The filter hub contains the global slicer dimensions.
- `filter_key` is generated in SQL from the exact slicer grain.
- Every global-slicer-responsive table carries `filter_key`.
- Power BI relationships connect report tables to the filter hub.
- Local/disconnected filters are intentional and documented.

## Pages

- Page count is purposeful, usually four or fewer to start.
- Navigation is full-width at top.
- Page title, section titles, and subtitles are positioned consistently and do not compete with chart titles.
- Global slicers are aligned and synchronized across pages.
- Local slicers sit inside the framed section they control.
- The top-right update card appears on every page.
- Each page has one clear purpose and a main visual.
- Section frames/cards make filter scope clear, especially when nested KPI cards sit beside charts.
- Helper interpretation text is attached to the chart/section it explains.
- Detail tables have only useful operational columns.
- No visual overlaps, stale hidden visuals, or copied bookmarks remain.

## Visuals

- KPI cards show prepared or context-safe metrics.
- Time series and forecasts use line charts.
- Breakdowns and distributions use bar/column charts.
- Listings use table visuals.
- Statistical curves explain whether they respond to global slicers.
- No DAX-heavy reconstruction of SQL metrics exists.

## Stamper

- `dbt_project.yml` includes `stamp_model('dashboard_<dashboard>')` for `pbi_tables`.
- PBIT has `stamper[run_ended_at]`.
- PBIT has a `days_since` or equivalent freshness measure.
- Stamper visuals filter to the current `dashboard_name`.
- No stale copied dashboard name remains.

## RLS

- SQL exposes needed RLS hooks, usually `id_eco` and `eco` for education dashboards.
- PBIT imports hooks when Power BI RLS needs them.
- Relationships propagate RLS through the filter hub.
- Docs mention the actual RLS table names and hooks.

## Docs And Deployment

- Open the final PBIT in the target Desktop build. Record the import result separately from data refresh, rendering and slicer behavior.
- For a local SSH tunnel, use the actual local forwarding port as `host,port` in Desktop. Verify reachability from Windows. A dbt profile may target a different tunnel. Distinguish the schema prefix entered in the PBIT from the full dbt schema.
- Docs page lists required database interfaces.
- Docs page lists required marts.
- Docs page includes the CSS `dbt_project.yml` activation snippet.
- Docs mention optional/required overriding for seeds or adapters.
- Docs match actual SQL aliases and PBIT imported tables.
