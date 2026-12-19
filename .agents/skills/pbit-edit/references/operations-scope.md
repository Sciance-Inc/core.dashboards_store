# Operations Scope

This skill separates package operations into four classes: allowed, experimental, forbidden, and Desktop-required.

## Allowed

Allowed operations are narrow scalar or layout patches on gabarit-style PBIT files.

### Inspection

- ZIP member inventory.
- Encoding detection.
- Parse `DataModelSchema`, `Report/Layout`, `UnappliedChanges`, `DiagramLayout`, `Settings`, `Metadata`.
- Parse nested JSON in layout `config`, visual `config`, and visual `filters`.
- Audit pages, dimensions, visual counts, visual types, positions, slicers, cards, textboxes, shape titles, images, resources, tables, columns, measures, relationships, and query references.
- Audit stale dashboard names such as `dashboard_pevr`.

### Safe Patch Set

- Change `Suffixe du schéma` in `DataModelSchema` and `UnappliedChanges`.
- Change the placeholder `NOM_TABLE` value in the gabarit `table` query.
- Change existing textbox helper text.
- Change existing shape title/subtitle text.
- Move/resize existing visuals by keeping outer container coordinates and nested layout position synchronized.
- Change existing simple literal filters such as `stamper.dashboard_name`.
- Replace a known stale dashboard token inside parsed JSON members only, after inspection proves the token is a copied artifact.
- Change theme JSON scalar values when the theme member exists and reparses.

These operations still require package validation and should be opened in Power BI Desktop before publication.

## Experimental

These can be explored on `/tmp` copies but should not be automated into production without user approval and Desktop validation:

- Duplicate an existing textbox or simple visual.
- Delete a visual.
- Add a new visual.
- Add a new page.
- Reassign grouping through `parentGroupName` / `singleVisualGroup`.
- Edit visual projections or prototype queries.
- Replace static images with different dimensions.
- Change DAX measures.
- Change M expressions beyond known gabarit parameters and table name/suffix substitutions.

Evidence: the gabarit temporary probe produced a valid ZIP/JSON duplicated textbox, but it was not validated in Power BI Desktop. Therefore duplication remains experimental.

## Forbidden

Do not perform these by package patching:

- Modify `SecurityBindings`.
- Rewrite `DataMashup`.
- Patch arbitrary PBIX binary model content.
- Hand-create full tables, columns, relationships, date tables, hierarchies, refresh metadata, or complex measures.
- Patch custom visual package internals under `Report/CustomVisuals/**`.
- Remove unknown members.
- Use broad string replacement across the whole ZIP.
- Use token replacement on binary members.
- Edit source PBIT/PBIX in place.

## Desktop-Required

Require Power BI Desktop or equivalent trusted tooling for:

- Creating production visuals.
- Creating production pages.
- Adding production tables and relationships.
- Validating M refresh and credentials.
- Validating privacy levels and gateway behavior.
- Validating visual rendering.
- Saving/exporting a final PBIT/PBIX after model-level changes.

Direct package validation proves only that ZIP and JSON structures are coherent. It does not prove Desktop can render or refresh the report.

## Decision Rule

If the operation changes an existing scalar value at a known path, it may be allowed.

If the operation changes package structure, visual identity, model identity, query semantics, binary payloads, or refresh behavior, it is experimental, forbidden, or Desktop-required.
