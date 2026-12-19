# PBIT Inspection Playbook

Use this when you need to inspect an existing `.pbit` without opening Power BI Desktop. A `.pbit` is a ZIP archive with JSON-like model and layout files.

## Useful Members

- `DataModelSchema`: tables, columns, measures, partitions, Power Query expressions, relationships.
- `Report/Layout`: pages, visual containers, visual types, positions, slicers, cards, query references.
- `Report/StaticResources/SharedResources/BaseThemes/*.json`: theme colors.
- `Report/StaticResources/RegisteredResources/**`: CSS/client logos and icons.
- `UnappliedChanges`: sometimes contains newer Power Query template code that has not been applied to `DataModelSchema`.

## Quick Commands

Follow the [Python validation procedure](../../pbit-edit/references/validation-checklist.md#python-commands). Use the packaged inspector and validator instead of writing a separate ZIP parser.

## What To Extract

From `DataModelSchema`:

- visible table names
- Power Query partition source for each table
- SQL schema/table targeted by each partition
- import vs DirectQuery mode
- columns and measures
- relationships, especially `filter_key`
- date auto tables
- `stamper` table and `days_since` measure

From `Report/Layout`:

- section/page names
- canvas width and height
- visual types and counts
- slicer positions and fields
- card positions and fields
- page/bookmark navigator placement
- query references used by each visual
- stale filters from copied dashboards

## Field Search Hints

Search decoded JSON for:

- `queryRef`
- `visualType`
- `filter_key`
- `stamper`
- `dashboard_name`
- `run_ended_at`
- `Suffixe du schema`
- `Mode anonyme`
- `Sql.Database`
- old dashboard names such as `dashboard_pevr` in copied pages

## Limits

Binary inspection can prove structure, fields, relationships, measures, and positions. It cannot prove the report visually renders correctly inside Power BI Desktop. If final visual polish matters, say whether Power BI Desktop/manual inspection was or was not performed.
