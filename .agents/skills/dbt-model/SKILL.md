---
name: dbt-model
description: Create or review dbt models, seeds, adapters and CSS overrides. Check dashboard prefixes, SQL aliases, project schemas and tags, AGPL headers, sqlfmt, grain tests and Power BI contracts in Dashboard Store.
---

# dbt Model

## Overview

Use this skill to add tables to `core.dashboards_store` without drifting from the repo's implicit architecture. The repo is not a normalized warehouse: it favors reusable marts plus dashboard-facing OBT/reporting tables with replicated filter keys and Power BI-ready shapes. Overriding is central to the dashboard-store architecture, not an edge case: the core defines shared contracts, while each CSS customizes business rules through seeds, adapters, and model overrides.

## Required checks for every new model

Use [Field Scout](../field-scout/SKILL.md) to check existing fields and joins before adding a model. Read [model conventions](references/model-conventions.md) and [dashboard prefixes](references/dashboard-prefixes.yml) before choosing a name. Check the target project's `dbt_project.yml` and the consuming CSS. Use [Hugo Juhel's models](references/canonical-examples.md) as style references, choosing an example with the same layer and grain.

- File, `ref()`, override key and local `schema.yml` use the same unique dbt name. New dashboard models use `<prefix>_<role>_<subject>` in every layer.
- Put the physical alias in the leading SQL `{{ config(alias="...") }}` after the exact Core licence and purpose comment. Drop the dashboard prefix for new physical aliases. Preserve existing published aliases when editing.
- Schema, tags, activation and the reporting stamper belong in `dbt_project.yml`. Verify effective values in the consuming manifest.
- Run [check_models.py](scripts/check_models.py) on new Core models. Run sqlfmt and check the licence on all touched SQL, including generated CSS files after rendering.

## Layer Decision

Choose the destination before writing SQL:

- Interface: only select, rename, type-shape, and expose needed raw columns from an external database. No business logic.
- Mart staging: clean, standardize, pad, bridge, or build reusable backbones.
- Mart feature: reusable facts shared by more than one dashboard or expected to become a common metric source.
- Mart dimension/mapper: stable mapping or friendly-name dimension reused across dashboards.
- Dashboard staging/features/dimensions: helper tables specific to one dashboard.
- Dashboard `pbi_tables`: final Power BI tables. The dbt model/file name must keep the dashboard prefix for uniqueness, for example `abstsm_report_*`, `cabstsm_report_*`, `eff_report_*`, or `rtmrt_report_*`; the physical/reporting object should keep the clean Power BI name through `config(alias="report_*")`. They should be shaped for report consumption and covered by dashboard-level stamper hooks.

Read [references/architecture-and-placement.md](references/architecture-and-placement.md) before adding a new family of tables or changing layer placement.

## Business Rules and Overriding

Never hide CSS-specific rules inside a core SQL `case` or `where` when the rule is expected to vary by school board. First ask whether the rule should be overridable by a CSS; if yes, encode it as a contract:

- Seed when the rule is a list, mapping, threshold, whitelist, comparable-school identification, school-group creation, payment-code selection, job category selection, coefficient, or other tabular configuration.
- Adapter when the rule needs SQL logic, source-specific joins, or a CSS-specific population/extraction.
- Model override when a CSS must replace a full core implementation.

Then apply the rule downstream with explicit joins. Use `inner join` when the seed/adapter selects the admissible perimeter, for example comparable schools, selected payment codes, school groups, selected predictive models, active statuses, and valid populations. Use `left join` plus a clearly named flag only when the report needs excluded rows too.

Read [references/business-rules-overrides.md](references/business-rules-overrides.md) before adding filters, mappings, comparable-school logic, school groups, payment-code selection, population identification, or any rule that could differ between CSS.

## Late Friendly Dimensions

Join friendly dimensions as late as possible:

- In marts, avoid joining `dim_mapper_*`, `dim_ecole`, school friendly names, or other display dimensions in `stg_*` tables unless the staging table's only purpose is to normalize that mapper. Keep staging on technical/natural keys and add friendly dimensions in `fact_*` or final reusable dimensions when needed.
- In dashboard folders, avoid pushing friendly dimensions into natural/report fact tables only for slicers. Prefer centralizing slicer-friendly labels and dashboard filter dimensions in the dashboard filter table (`report_filters` or equivalent), then relate report tables through `filter_key`.
- Keep low-level identifiers such as `id_eco`, `eco`, `fiche`, `code_perm`, `matr`, and `ref_empl` available long enough for joins, tests, and RLS.

## No Dead Code

Never keep dead code in a model, seed, adapter, schema contract, or interface. Every selected column, CTE, macro call, test, variable, and documented field must have a current downstream purpose.

For interfaces, be especially strict: expose only raw fields consumed by the current downstream models. If a source field is not used by the requested table, validation, join, filter, or test, remove it. Do not keep columns for possible future audit, convenience, or "just in case" traceability.

## SQL Does the Heavy Lifting

Power BI is a presentation layer in this repo. Minimize calculations in Power BI as much as possible:

- Compute metrics, aggregates, cubes, rollups, rates, comparisons, flags, forecast outputs, and filter keys in SQL.
- Shape `pbi_tables` so Power BI can mostly display, slice, and relate prepared data.
- Prefer SQL `group by cube`, `rollup`, CTE aggregations, and precomputed report tables over DAX measures for business logic.
- Do not defer heavy transformations to the `.pbit` when they can be tested, documented, versioned, and reused in dbt. Treat Power BI as the presentation surface, not the computation engine.

## Implementation Workflow

1. Find a nearby model with the same layer, grain, and domain.
2. Copy the local shape, not just the SQL syntax: file prefix, `config(...)`, aliases, indexes, CTE rhythm, filter keys, and schema.yml tests.
3. Add the AGPL SQL header used in `tooling/licence/sql-header.txt` for SQL models.
4. Never use apostrophes in SQL file header cartouches or leading Jinja block comments, including French contractions. Prefer imperfect wording such as `l interface` or `d absenteisme`; apostrophes can break Jinja parsing.
5. Use short, named CTEs that reveal the pipeline: raw extraction, standardization, padding/backbone, aggregation, metadata, final select.
6. Put business explanation in a leading Jinja comment when the grain or algorithm is non-obvious. Keep inline comments for local traps, and keep those leading comments apostrophe-free.
7. Delay friendly-dimension joins until facts, reusable dimensions, or dashboard filter tables; do not inflate staging tables with labels.
8. Before finishing each layer, delete unused columns, unused CTEs, passthrough fields, tests, docs, variables, and interface fields that are not consumed by the current implementation.
9. Precompute Power BI-facing metrics, rollups, cubes, and comparisons in SQL before the `pbi_tables` boundary.
10. For `pbi_tables`, keep the dashboard prefix in the dbt model name and remove it only through `config(alias="report_*")`; do not name a final report model directly `report_*` when it can collide with another dashboard.
11. Add indexes through `core_dashboards_store.create_*_index` for reused, joined, or large tables. Match the grain columns and common join keys.
12. Update the `schema.yml` in the same SQL directory with the model description, column descriptions for public/reused surfaces, and `resolution` tests for the intended grain.
13. Update `dbt_project.yml` only when the new model family needs tags, schema routing, stamper hooks, seed config, or materialization overrides.
14. If the table depends on a new mandatory seed/adapter contract, update the CSS template and nightly project with plausible defaults.
15. Run the checks above, confirm the selected nodes, then run a targeted build when authorized.

## References

- [references/architecture-and-placement.md](references/architecture-and-placement.md): layer responsibilities, OBT/reporting shape, seeds/adapters, stale doc warnings.
- [references/business-rules-overrides.md](references/business-rules-overrides.md): central overriding architecture, CSS-specific business rules, seeds/adapters, and join/filter patterns.
- [references/sql-style-and-performance.md](references/sql-style-and-performance.md): SQL style, CTEs, window functions, padding, indexes, incremental tables, aliases.
- [references/documentation-and-tests.md](references/documentation-and-tests.md): schema.yml, column docs, seed/adapters contracts, tests, docs pages.
- [references/canonical-examples.md](references/canonical-examples.md): reference models and known documentation gaps.

## Output Contract

When finishing a change, report:

- Files changed.
- Layer decision and why.
- Grain/resolution test added or preserved.
- Validation command run, or why validation could not run.
- Any repo docs that were contradicted by current code.
