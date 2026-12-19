# Dashboard Bootstrap Workflow

## Inputs to Confirm

Before editing, identify:

- dashboard slug, for example `absenteeism`, `retirement`, `predictive_view_aggregated`;
- domain folder, for example `educ_serv`, `human_resources`, `org_scolaire`, `direction_generale`;
- short dbt prefix, for example `abstsm`, `cabstsm`, `prdctv_vw`, `rtmrt`;
- required interfaces, marts, seeds, adapters, vars, and RLS hooks;
- whether business rules vary by CSS and therefore must be seeds/adapters/overrides.

Prefer current code over stale docs when naming conventions conflict.

## Model Tree

Create the dashboard under:

```text
models/dashboards/<domain>/<dashboard>/
  pbi_tables/
    schema.yml
  staging/       # only when dashboard-specific intermediate logic is needed
  features/      # only when dashboard-owned facts are needed
  dimensions/    # only when dashboard-owned dimensions are needed
  adapters.yml   # only when the dashboard defines CSS SQL contracts
```

Use one folder per dashboard. Put reusable logic in marts instead of dashboard folders when another dashboard can consume it.

## Power BI Boundary

Power BI is only the presentation layer. During bootstrap, design `pbi_tables` so they already contain the calculations needed by the report:

- aggregates, cubes, and rollups;
- rates and weighted rates;
- CSS/school/group comparisons;
- forecast series and running totals;
- flags, categories, and filter keys.

Do not plan a dashboard where the `.pbit` performs the heavy business computation. SQL/dbt should own the testable and versioned logic.

## Prefix and Alias

Use a short prefix in dbt model file names to avoid collisions:

- `abstsm_report_filters.sql`
- `cabstsm_report_filters.sql`
- `prdctv_vw_report_aggregated_metrics.sql`
- `rtmrt_report_filters.sql`

Expose clean Power BI names with `config(alias="report_*")` or `config(alias="stg_*")` when the prefix exists only for dbt uniqueness.

## dbt_project.yml

Add a dashboard node under:

```yaml
models:
  core_dashboards_store:
    dashboards:
      <domain>:
        <dashboard>:
          +tags: ["<dashboard>"]
          +schema: "dashboard_<dashboard>"
          pbi_tables:
            +post-hook:
              ["{{ core_dashboards_store.stamp_model('dashboard_<dashboard>') }}"]
```

If the dashboard has seeds, add the matching seed config under:

```yaml
seeds:
  core_dashboards_store:
    dashboards:
      <domain>:
        <dashboard>:
          +tags: ["<dashboard>"]
          +schema: "dashboard_<dashboard>"
```

Follow nearby dashboard schema naming when the domain has an existing variant.

## Stamper

Do not modify `macros/introspection/stamper.sql` for a standard dashboard.

Required wiring:

- global hooks: `init_metadata_table()` and `purge_metadata_table()`;
- dashboard post-hook only on `pbi_tables`;
- stamp name usually `dashboard_<dashboard>`.

The repo docs explicitly recommend stamping reporting tables, not every staging/helper table.

## Reporting Artifact

A dashboard is represented by a `.pbit` under `reporting/<domain>/<dashboard>/`.

Copy `reporting/gabarit_tdb/gabarit.pbit` to `reporting/<domain>/<dashboard>/<dashboard>.pbit` before editing the new report. Confirm the two files are initially byte-identical. Do not copy a different dashboard. Existing `.pbit` basenames may have historical typos; do not rename old PBITs unless the task explicitly includes Power BI artifact cleanup.

## schema.yml

Add a local `schema.yml` alongside the SQL in each populated folder. Document only the models in that folder with these details.

- model descriptions;
- `resolution` tests for table grain;
- column descriptions for public/report/reused surfaces;
- seed/adapters descriptions and column tests when relevant.

See `models/dashboards/educ_serv/predictive_view_aggregated/pbi_tables/schema.yml` for model and column descriptions.

## Business Rule Contracts

When the dashboard needs CSS-specific rules, create a seed or adapter contract instead of hard-coding the rule:

- comparable schools and school groups: seed/config table;
- payment code selection: seed whitelist joined downstream;
- population identification: adapter;
- source-specific extraction: adapter;
- full replacement: CSS model override.

Downstream models should usually `inner join` to mandatory perimeter/configuration seeds. Use `left join` plus flags only when excluded rows must remain visible.

## Validation

Use focused validation:

```bash
sqlfmt <touched sql files or folders>
dbt build --select <new_model>+
```

When credentials or Fabric profile are unavailable, report that limitation and at least validate structure by inspection and targeted searches.
