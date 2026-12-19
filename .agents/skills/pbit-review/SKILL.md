---
name: pbit-review
description: Design, extend or review Power BI reports in Core. Check PBIT conventions, SQL aliases, imports, layout, slicer synchronization, DAX scales, filters, RLS and freshness.
---

# PBIT Review

## Overview

Use this skill when working on Power BI dashboard artifacts in `core.dashboards_store`, especially `.pbit` templates under `reporting/**` and their matching `models/dashboards/**/pbi_tables`. The target style is the dashboard family represented by `retirement`, `absenteeism`, and `chronic_absenteeism`: SQL does the heavy lifting, Power BI imports prepared report tables, and pages present a polished but utilitarian CSS-facing dashboard.

This skill complements `$dbt-model` and `$pbit-create`. Use those skills for dbt table implementation and dashboard bootstrapping; use this skill to make the Power BI report design, data model, slicers, stamper, and visual structure match the established style.

Use `$pbit-edit` for package work on every Core PBIT, including existing dashboards. Follow its Desktop import checks before delivery.

## Review requirements

For every PBIT review, read [PBIT review conventions](references/pbit-review-checklist.md), [layout and visuals](references/layout-and-visuals.md), [data and connections](references/data-model-and-connections.md) and [package validation](../pbit-edit/references/validation-checklist.md). Review the affected SQL, model and visuals together. Use the Python checks even for a review without edits. Identify each affected page, object or query, the violated convention, user impact and verification evidence. Distinguish structural checks, Desktop import and tests with data.

## First Pass

1. Inspect the paired SQL and PBIT before changing anything:
   - `models/dashboards/<domain>/<dashboard>/pbi_tables/**`
   - `reporting/<domain>/<dashboard>/*.pbit`
   - `dbt_project.yml`
   - the closest docs page in `tooling/docs/content/{fr,en}/3.using/4.dashboards/**`
2. Use `reporting/gabarit_tdb/gabarit.pbit` as the starting template for a new artifact, then compare against `retirement`, `absenteeism`, and `chronic_absenteeism`.
3. Read [references/reference-dashboards.md](references/reference-dashboards.md) to understand the observed page, visual, and table patterns before designing a new report.
4. Keep Power BI as presentation. Move metric logic, cubes, rollups, padding, bracketing, forecasts, comparisons, and row-level report grain into SQL first.
5. Prefer `retirement` and `chronic_absenteeism` for the current target style when their patterns conflict with `absenteeism`; note the divergence if you intentionally reuse the older `absenteeism` layout.

## Data Model Rules

Build the model around SQL-prepared `pbi_tables`:

- Every dashboard-facing table should come from `models/dashboards/<domain>/<dashboard>/pbi_tables`.
- Use a dedicated schema `dashboard_<dashboard>` and import-mode Power BI tables from that schema.
- Use short dbt file prefixes for uniqueness, but expose readable SQL aliases such as `report_filters`, `report_absences_high_level_metrics`, or `report_daily_absences_rate`.
- Add or preserve the `pbi_tables` `stamp_model('dashboard_<dashboard>')` post-hook in `dbt_project.yml`.
- Import the metadata table from `<schema_prefix>_metadata.stamper`, not from the dashboard schema.

Power BI should mostly display these prepared tables. DAX is acceptable for context-sensitive display measures such as weighted averages, selected-period labels, freshness color thresholds, or visual-only Lorenz series, but not for business rules or core metric definitions.

Read [references/data-model-and-connections.md](references/data-model-and-connections.md) before wiring or reviewing imports, parameters, relationships, or anonymization.

## Filters And Relationships

Use a filter hub by default:

- Create one central `report_filters` or `report_<subject>_filters` table with the slicer dimensions, `filter_key`, and RLS hooks.
- Generate `filter_key` in SQL from the exact slicer grain.
- Carry the same `filter_key` on every report table that must respond to page slicers.
- In Power BI, relate each filterable table to `filters` / `report_filters` through `filter_key`.
- Avoid disconnected slicers unless the page intentionally needs a local visual-only filter; document the exception.

Choose filters from the user workflow, not from raw table availability. The observed dashboards use compact, repeated slicers for year, school/workplace, population/category or HR status dimensions. Place global slicers consistently across pages, and add local slicers only for detail pages or forecast pages that have genuinely different grain.

## Stamper

Every dashboard page must show freshness:

- SQL/dbt: ensure `dbt_project.yml` stamps the dashboard `pbi_tables`.
- Power BI: import `stamper` from `<prefix>_metadata.stamper`.
- Add a `days_since` measure equivalent to days from `min(run_ended_at)` to today.
- Place a small update card near the top right on every page.
- Filter the stamper visual to the current `dashboard_name`; audit copied pages for stale filters from another dashboard.

Read [references/stamper-and-rls.md](references/stamper-and-rls.md) before changing freshness cards, metadata imports, or RLS hooks.

## Page Design

Use a dense, operational layout:

- Start with four pages or fewer: overview/state, nature/breakdown, concentration/detail/calculator, and listing/forecast when needed.
- Prefer a 1500px-wide canvas for new dashboards; preserve 1340px only when extending an existing report that already uses it.
- Put navigation at the top across the full width, then a page title band and a short interpretation/helper text block.
- Put synchronized slicers in a consistent row near the top of every page; use nested cards/frames to show which filters apply to which section when the page mixes global and local scopes.
- Keep the update card on the top right.
- Use visible section frames/cards to group a KPI, its chart, and its helper text; use titles and subtitles inside those frames to explain scope, metric grain, and comparison baseline.
- Use a repeated rhythm: KPI card on the left, primary chart on the right, then lower framed sections for decomposition, distribution, concentration, forecast, or detail tables.
- Use long vertical pages when needed rather than cramming charts.
- Keep the Sciance/client footer and CSS visual resources from the template family.

Read [references/layout-and-visuals.md](references/layout-and-visuals.md) before placing pages, slicers, KPI cards, charts, tables, or navigation.

## Metrics And Visual Choices

Select visuals that match the grain:

- KPI cards for one selected aggregate, current-year values, or high-level means.
- Line charts for time series, forecasts, survival/retention curves, cumulative curves, and concentration curves.
- Column/bar charts for dimension breakdowns, event distributions, age distributions, and etape/category comparisons.
- Tables only for action-oriented detail listings with identifiers, dates, duration, reason, or school context.
- Avoid decorative visuals that do not answer a metric question.

If the visual needs a denominator, population, grouping bracket, inclusion rule, comparable-school logic, or payment-code selection, encode that rule in SQL with overridable seeds/adapters before it reaches Power BI.

## Workflow

1. Inventory the intended user questions and map them to pages.
2. Define the SQL grains needed for each page and identify which existing marts can provide them.
3. Build or verify `pbi_tables`, `report_filters`, `filter_key`, RLS hooks, resolution tests, and stamper wiring.
4. Wire the PBIT imports with standard parameters and import mode.
5. Add relationships from report tables to the filter hub and date tables only when useful.
6. Lay out pages with the observed style: navigation, intro, slicers, update card, KPI/chart sections, footer.
7. Keep DAX limited to presentation/context measures.
8. Validate the PBIT against [references/pbit-review-checklist.md](references/pbit-review-checklist.md).

## References

- [references/reference-dashboards.md](references/reference-dashboards.md): observed patterns from retirement, absenteeism, and chronic_absenteeism.
- [references/data-model-and-connections.md](references/data-model-and-connections.md): import-mode SQL connection, parameters, aliases, relationships, anonymization, and SQL-heavy boundary.
- [references/layout-and-visuals.md](references/layout-and-visuals.md): page anatomy, canvas sizes, slicer placement, visual selection, metric/page patterns.
- [references/stamper-and-rls.md](references/stamper-and-rls.md): stamper wiring, freshness cards, RLS hooks, and common copy artifacts.
- [references/pbit-review-checklist.md](references/pbit-review-checklist.md): final review checklist for data model, visuals, filters, freshness, and docs.
- [references/pbit-inspection-playbook.md](references/pbit-inspection-playbook.md): how to inspect PBIT internals without opening Power BI Desktop.

## Output Contract

When finishing dashboard-style work, report:

- PBIT/reporting artifact changed or created.
- SQL `pbi_tables` and filter hub used by the report.
- Pages added or changed and the main visual per page.
- Slicers, relationships, `filter_key`, stamper card, and RLS hook status.
- Validation performed, including any PBIT inspection or manual Power BI limitation.
