# Stamper And RLS

The stamper is part of the visual contract of core dashboards. It proves when each reporting table was last refreshed and gives users a visible freshness signal.

## dbt Stamper Wiring

The repo uses global hooks in `dbt_project.yml`:

```yaml
on-run-start:
  - "{{ core_dashboards_store.init_metadata_table() }}"
on-run-end:
  - "{{ core_dashboards_store.purge_metadata_table() }}"
```

Each dashboard `pbi_tables` section should stamp its dashboard schema:

```yaml
models:
  core_dashboards_store:
    dashboards:
      <domain>:
        <dashboard>:
          +schema: "dashboard_<dashboard>"
          pbi_tables:
            +post-hook:
              [
                "{{ core_dashboards_store.stamp_model('dashboard_<dashboard>') }}",
              ]
```

The stamper table contains:

- `dashboard_name`
- `table_name`
- `run_ended_at`
- `idx`

The purge keeps the latest stamp per dashboard/table. Stamp only reporting tables, not every upstream model.

## Power BI Stamper Import

Import the Power BI `stamper` table from the metadata schema:

```text
<Prefixe du schema>_metadata.stamper
```

Do not import it from `dashboard_<dashboard>`.

The PBIT should include a `days_since` measure equivalent to:

```DAX
days_since = DATEDIFF(CALCULATE(MIN(stamper[run_ended_at])), TODAY(), DAY)
```

The exact formatting can vary, but the card should show the update date and support freshness coloring.

## Visual Placement

Every page should have a small freshness card near the top right. Reference positions:

- `retirement`: around `x=1174, y=106`, width about `305`
- `absenteeism`: around `x=1040, y=104`, width about `281`
- `chronic_absenteeism`: around `x=1202, y=108`, width about `281`

For new 1500px pages, follow the retirement/chronic top-right placement.

## Required Filters

The stamper visual must be filtered to the current dashboard:

```text
stamper.dashboard_name = "dashboard_<dashboard>"
```

Audit copied pages. The retirement PBIT inspection found stale copied stamper filters from another dashboard in some visuals; a new dashboard must not ship with that artifact.

## RLS Hooks

Dashboard SQL tables should expose RLS hooks at the table that controls filtering:

- Education dashboards usually expose `id_eco` and `eco` on `report_filters`.
- Detail/listing tables may also expose `id_eco` and `eco` if RLS is applied directly to them.
- HR dashboards may use workplace/employee-related hooks depending on the policy.

For education dashboards, use the `report_filters` table as the main RLS hook when all filterable report tables relate to it by `filter_key`.

## Power BI RLS Caveat

The inspected PBITs do not always import every RLS column described by SQL/docs. For example, education SQL exposes `id_eco`/`eco`, but the PBIT model may not list all of those columns.

When the request includes RLS or deployment readiness:

- verify the SQL table exposes the hook;
- verify the PBIT imports the hook if Power BI needs it;
- verify relationships propagate the filter;
- document any gap between docs, SQL, and PBIT.

## Review Checklist

Before finishing:

- `dbt_project.yml` stamps `pbi_tables` for the correct `dashboard_<dashboard>`.
- PBIT imports `stamper` from `_metadata`.
- Every page has a visible update card.
- The update card filters `dashboard_name` to the current dashboard.
- `days_since` or equivalent freshness logic exists.
- RLS hooks are present in SQL and in PBIT when needed.
- No copied stale dashboard filters remain.
