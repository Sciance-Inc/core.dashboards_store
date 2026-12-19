# Data Model And Connections

Power BI dashboards in this repo are presentation artifacts over SQL-prepared reporting tables. The default answer to a missing calculation is to add or adjust a dbt table, not to add heavy DAX or Power Query logic.

## SQL Boundary

Compute these in SQL before the Power BI boundary:

- metric numerator and denominator
- weighted rates and pre-aggregations
- CSS comparisons and rollups
- cubes, rollups, paddings, and complete date/backbone grids
- forecast and survival outputs
- Lorenz/concentration data
- inclusion/exclusion flags
- filter keys and RLS hooks
- friendly labels needed for report filters

Power BI may keep lightweight context measures:

- selected-context weighted average when the visual selection changes the denominator
- `days_since` for freshness coloring
- visual-only label or formatting measures
- series split measures when the underlying SQL table already contains the values

## Core/CSS Overriding

The architecture depends on overriding. The core provides reusable dashboard logic; each CSS can customize business rules by overriding seeds, adapters, or full models.

Do not bury CSS-specific rules directly in dashboard Power BI artifacts. If the rule can vary between CSS, encode it upstream:

- seed for brackets, groups, whitelists, thresholds, mappings, comparable-school groups, school groups, payment-code selections, or other tabular configuration
- adapter for source-specific SQL logic or a CSS-specific extraction
- model override only when the CSS must replace a whole implementation

Apply those rules in SQL with explicit joins. Use `inner join` when the rule selects the admissible perimeter. Use `left join` plus a named flag only when excluded rows still need to be visible.

## Friendly Dimensions

Join friendly dimensions late:

- Do not add `dim_mapper_*`, `dim_ecole`, school friendly names, or other display labels to mart `stg_*` tables just for Power BI.
- Prefer joining friendly dimensions in final facts, reusable dimensions, or dashboard `report_filters`.
- In dashboard folders, avoid pushing filter-only friendly dimensions into natural fact tables. Put them in the filter hub when the purpose is slicers.
- Preserve technical keys such as `id_eco`, `eco`, `fiche`, `code_perm`, `matr`, and `ref_empl` long enough for joins, tests, and RLS.

## PBIT Import Pattern

Use import mode. The reference PBITs import report tables with `Sql.Database(...)` and parameters:

- `Ip du serveur`
- `Nom de la base de donnees`
- `Prefixe du schema`
- `Suffixe du schema`
- `Mode anonyme`
- `Colonnes sensibles` when anonymization is needed

The schema expression should be equivalent to:

```powerquery
nom_du_schema = Text.Combine({#"Prefixe du schema", #"Suffixe du schema"})
```

The dashboard suffix should match the dbt schema:

```powerquery
Suffixe du schema = "_dashboard_<dashboard>"
```

The stamper uses the metadata schema, not the dashboard schema:

```powerquery
nom_du_schema = Text.Combine({#"Prefixe du schema", "_metadata"})
nom_de_la_table = "stamper"
```

## Table Naming

In dbt:

- keep model files uniquely prefixed, for example `abstsm_report_daily_absences_rate.sql`
- expose readable physical aliases with `config(alias="report_daily_absences_rate")`
- keep the Power BI table name short and domain-friendly, for example `daily_absences_rate`

The target naming flow is:

```text
dbt file: abstsm_report_daily_absences_rate.sql
SQL table alias: report_daily_absences_rate
PBI model table: daily_absences_rate
```

## Filter Hub Relationships

The standard model is a one-hop filter hub:

```text
report_table.filter_key -> filters.filter_key
```

The filter table contains:

- the global slicer dimensions
- `filter_key`
- RLS hooks such as `id_eco` and `eco` when relevant
- friendly display labels for slicers

Every table that must respond to the global slicers needs the same `filter_key`. If a table cannot carry it because its grain is different, decide explicitly:

- add a separate local slicer for that page;
- add a bridge/filter table;
- or document why it intentionally does not respond to global filters.

Avoid accidental disconnected filters. In the reference set, `absenteeism` has a useful long-absence listing, but its inspected PBIT did not include a `filter_key` relationship for `bris_service`; do not copy that as the default pattern.

## Anonymization

For PBITs with sensitive fields, prefer the newer chronic_absenteeism/gabarit-style function:

- keep a `Mode anonyme` parameter
- keep a `Colonnes sensibles` parameter/list
- compute the intersection between configured sensitive columns and actual table columns
- apply anonymization with `Text.From(value)` to avoid numeric identifier errors

Do not anonymize in a way that removes required join keys before SQL or Power BI relationships are built.

## Data Model Review

Before finishing, inspect `DataModelSchema` inside the PBIT and verify:

- all report tables are import mode
- every visible report table points to the intended SQL table
- `Suffixe du schema` matches `dashboard_<dashboard>`
- `stamper` points to `_metadata.stamper`
- each slicer-responsive table has a `filter_key` relationship
- RLS columns needed by docs/policy are actually imported when Power BI RLS depends on them
- DAX measures are presentation/context measures, not hidden business logic
