# Validation Checklist

Run these checks after any patch. Do not report success until the relevant checks pass.

## Package Integrity

- Source file was not edited in place.
- Output file is a new PBIT/PBIX path.
- ZIP opens successfully.
- `unzip -t <output>` succeeds when available.
- For direct patches, preserve member names and opaque content. Never manually edit, remove or transplant `SecurityBindings`.
- For a compiler export, review member differences. If `UnappliedChanges` disappears, compare every pending query and parameter by name and M expression against the final model. Resolve missing or divergent edits in Desktop before proceeding. Check bookmark order and state, custom visuals and resources after compilation.

## JSON Parsing

Parse all modified JSON members:

- `DataModelSchema`
- `Report/Layout`
- `UnappliedChanges` when present
- theme JSON when changed

Parse nested JSON:

- `Report/Layout.config`
- every `visualContainers[*].config`
- every non-empty `visualContainers[*].filters`
- `lastLoadedAsTableFormulaText` when changed and when it is JSON

## Layout Consistency

- Page count is expected.
- Visual count per page is expected.
- Each visual `config.name` is unique within the page.
- `x/y/z/width/height` on the outer visual container matches `config.layouts[*].position` when both exist.
- `parentGroupName` points to an existing `singleVisualGroup` in the same section.
- `z` and `tabOrder` are not obviously duplicated or incoherent after a structural operation.

## Data Model Consistency

- Tables referenced by visuals exist in `DataModelSchema`.
- Fields referenced by `queryRef`, `SourceRef`, `projections`, and `prototypeQuery` exist in the target table when that can be checked.
- Relationships still parse and retain expected table/column names.
- `stamper` table still contains `dashboard_name`, `table_name`, `run_ended_at`, and `idx`.
- `days_since` or equivalent measure remains when expected.

## Gabarit-Specific Checks

- `Suffixe du schéma` changed in both `DataModelSchema` and `UnappliedChanges` when both exist.
- The placeholder `table` query still has a single clear `NOM_TABLE = "...";` line.
- The stamper query still reads `<prefix>_metadata.stamper`.
- The stamper card filter points to the target `dashboard_<name>`.
- No stale old dashboard name remains unless explicitly documented.
- If parsed-JSON token replacement was used, each replaced token and occurrence count is reported.

## Resource Checks

- Every declared `resourcePackages` item exists in the ZIP.
- Every image `ResourcePackageItem.ItemName` points to a declared and existing item.
- Theme JSON parses after changes.

## Desktop Validation

1. Record the target edition (Desktop or Desktop for Report Server), version and candidate SHA-256. Open the final file in that executable. A file association may point to a different edition.
2. Verify the expected parameter fields in the template dialog. A running process, splash screen, empty report or connector warning is inconclusive. Stop before loading data unless in scope. Leave unrelated sessions alone.
3. If Desktop reports corruption or `MashupValidationError`, open the last working revision in the same build. Compare package changes with `inspect_pbit.py --baseline`. A changed layout with retained bindings warrants investigation. This warning alone cannot determine the cause. Rebuild from source with Desktop or pbi-tools and repeat the checks on the final candidate.
4. Verify the delivered file matches the tested SHA-256. Record separately whether data loaded, pages rendered and interactions worked. For synced slicers, switch the selection across pages and check for double counting on shared facts.

Core Efficacité regression case on Desktop RS 2.147.5030.0: `d3357b7` reached the parameter dialog. Only `Report/Layout` changed in `0df2f4c`, which passed extraction but failed import. The rebuilt `2cd3317` opened with the same layout bytes and equivalent model JSON. The experiment isolates the packaging change without identifying a specific internal validation rule.

## Python commands

Run from the Core root with Python 3.10+ and a working baseline. Use separate temporary paths.

```bash
ops=.agents/skills/pbit-edit/scripts
python "$ops/inspect_pbit.py" "$source" --json
python "$ops/inspect_pbit.py" "$candidate" --baseline "$source"
python "$ops/validate_pbit.py" "$candidate" --baseline "$source"
```

For a scalar edit on a gabarit copy, verify nonzero counts for requested replacements. Substitute the actual slug and alias.

```bash
python "$ops/patch_gabarit.py" "$source" "$candidate" \
  --dashboard-suffix _dashboard_attendance_review \
  --stamper-dashboard dashboard_attendance_review --table-name report_filters
python "$ops/validate_pbit.py" "$candidate" --dashboard attendance_review
```

Check SQL aliases against the enabled CSS manifest and require a synchronized single-select slicer when applicable. Example for Efficacité:

```bash
python "$ops/validate_pbit.py" "$candidate" --baseline "$source" \
  --dashboard efficacite --manifest "$css/target/manifest.json" \
  --slicer eff_report_indices_besoin.type_indice ACP Efficacité Comparable Trajectoire
```

The structural validator rejects broken ZIP/JSON, missing resources, invalid relationship endpoints, orphaned groups and mismatched positions. Baseline comparison flags losses of pages, visuals, model fields, pending queries and relationships, and changes in bookmark state. Review intentional removals individually. Compare listed measure and query changes with the request. The alias check covers literal `NOM_TABLE` assignments. Trace dynamic M, renamed columns, visual interactions and filters manually.

The retained-bindings warning is diagnostic. Even a clean structural result requires the Desktop import check above. Compare the printed SHA-256 with the delivered file. Never manually remove bindings or pending changes to silence an error.
