---
name: pbit-edit
description: Inspect, edit and validate Core Power BI templates under reporting/**. Use for PBIT/PBIX package review, gabarit patches, slicer or model changes, Desktop import failures, corrupted file errors and MashupValidationError.
---

# PBIT Edit

## Overview

Apply the import checks to every changed Core PBIT. Direct scalar patches are limited to packages matching the contract of `reporting/gabarit_tdb/gabarit.pbit`.

For visual style and dashboard layout decisions, use `$pbit-review`. Use this skill when the task is about opening, inspecting, patching, repacking, or validating the `.pbit` / `.pbix` package itself.

## Inspection, editing and review

Use the [Power BI review conventions](../pbit-review/references/pbit-review-checklist.md) and [package checklist](references/validation-checklist.md) on every changed PBIT. Run the provided [read-only validator](scripts/validate_pbit.py) on the final candidate and compare with the working baseline. Run [inspect_pbit.py](scripts/inspect_pbit.py) for inventory and [patch_gabarit.py](scripts/patch_gabarit.py) only for supported scalar edits. See the [commands and limits](references/validation-checklist.md#python-commands).

## Non-Negotiable Workflow

1. Never edit the source PBIT/PBIX in place.
2. Copy the artifact to `/tmp` or another explicit temporary path first.
3. Inspect ZIP members and parse `DataModelSchema` and `Report/Layout` before deciding whether edits are allowed.
4. Patch only known, targeted JSON paths.
5. Write a temporary candidate. For structural changes use a complete Desktop export or pbi-tools compilation. Do not transplant compiled visuals into an older ZIP and assume the package remains valid.
6. Compare the candidate with the source using `python3 scripts/inspect_pbit.py candidate.pbit --baseline source.pbit` and the [validation checklist](references/validation-checklist.md). Check any pending Power Query edits before accepting a rebuild.
7. Before replacing or publishing a changed PBIT, open the exact final bytes in the target Power BI Desktop edition and version. For parameterized templates verify that the expected parameter form appears. Repeat after any repack. ZIP, JSON and pbi-tools extraction can all succeed on a file Desktop rejects.
8. If import fails, retain the working source and diagnose on copies. If Desktop is unavailable, identify the candidate as unverified and keep it separate unless the user requests delivery for manual testing. Report import, data refresh and visual checks separately.

Read [references/gabarit-contract.md](references/gabarit-contract.md) before editing the gabarit or a derivative.

## Allowed Operations

These are allowed for gabarit-style PBIT files after inspection confirms the expected paths:

- Inspect ZIP members, file sizes, and encodings.
- Parse `DataModelSchema`, `Report/Layout`, `UnappliedChanges`, `DiagramLayout`, `Settings`, and `Metadata` when they are JSON.
- Change the dashboard schema suffix in the `Suffixe du schéma` query, updating both `DataModelSchema` and `UnappliedChanges` when both exist.
- Change the placeholder SQL table name in an existing query such as `NOM_TABLE = "nom_de_la_table"`.
- Change text inside an existing textbox visual.
- Change text inside an existing shape title/subtitle visual.
- Move or resize an existing visual by editing its `layouts[0].position`.
- Change an existing simple literal filter, especially the stamper `stamper.dashboard_name = 'dashboard_<name>'` filter.
- Audit relationships, visual query references, slicer fields, table imports, and stale dashboard names.
- Replace a known stale dashboard token inside parsed JSON members only, after inspection proves the token is a copied gabarit artifact.
- Replace an existing static resource only if the path, format, and intended usage are known; still require Desktop validation.

Use [scripts/inspect_pbit.py](scripts/inspect_pbit.py) for package inventory and [scripts/patch_gabarit.py](scripts/patch_gabarit.py) for temporary scalar patch candidates.

## Experimental Only

These may be tested only on temporary copies unless the user explicitly accepts the risk and will validate in Power BI Desktop:

- Duplicating an existing textbox or simple visual.
- Adding a new visual container.
- Deleting a visual container.
- Adding a new page.
- Editing visual projections or query structures.
- Editing DAX measures beyond simple existing-expression replacement.
- Replacing images with different dimensions or semantics.

The gabarit probe showed a duplicated textbox can produce valid ZIP/JSON and increase the visual count, but it was not validated in Power BI Desktop. Treat that as structural plausibility, not production safety.

Visual container identity is an internal Power BI contract. Do not invent visual names, parent groups, `tabOrder`, projections, `prototypeQuery`, `query`, or `dataTransforms` as a production fix. Preserve existing identities for scalar edits, and let Power BI Desktop, PBIP, or pbi-tools create identities for new visuals.

## Forbidden Operations

Do not do these through direct package patching:

- Do not modify `SecurityBindings`.
- Do not modify binary `DataMashup` directly.
- Do not edit an arbitrary PBIX model when the model is binary or not represented by the same parseable JSON members.
- Do not add production relationships, tables, pages, or complex visuals by hand-editing package JSON.
- Do not add production `Report/Layout` visuals by hand when they need field bindings, generated visual identity, parent groups, or synchronized `query` / `dataTransforms`.
- Do not patch custom visual packages under `Report/CustomVisuals/**`.
- Do not remove unknown package members.
- Do not claim a PBIT/PBIX renders correctly unless it was opened or validated by Power BI Desktop or an equivalent trusted tool.

If the requested change falls here, say that the correct tool is Power BI Desktop, PBIP/pbi-tools if available, or a manual Desktop edit followed by package inspection.

## Required Template Conditions

The skill can manipulate a file only if the artifact satisfies the gabarit contract:

- It is a readable ZIP package and is not encrypted.
- It contains `DataModelSchema` and `Report/Layout`.
- Those members decode as JSON, usually UTF-16 little-endian.
- `Report/Layout.sections[*].visualContainers[*].config` is stringified JSON.
- Existing visual paths contain the text, title, position, or filter being changed.
- The gabarit has a `Suffixe du schéma` query or an equivalent known schema suffix query.
- The stamper table and card use `stamper.dashboard_name` and `stamper.run_ended_at`.
- Direct patches preserve opaque members. Copying `SecurityBindings` unchanged gives no assurance of Desktop acceptance.

If any condition is missing, fall back to inspection-only and report the missing precondition.

## Validation Contract

After every patch, prove:

- `unzip -t` or Python ZIP open succeeds.
- Direct patch entry names are preserved. For a full rebuild, review every added or omitted member.
- `DataModelSchema` reparses as JSON.
- `Report/Layout` reparses as JSON.
- `UnappliedChanges` reparses when present.
- Page count and visual counts are expected.
- The exact targeted values changed.
- No old dashboard name remains when renaming a dashboard suffix or stamper filter, unless documented as expected.
- For any `Report/Layout` change beyond scalar text, filters, or positions, prove that visual identity, parent groups, `tabOrder`, field projections, `query`, and `dataTransforms` remain synchronized. Treat this as a diagnostic only; Desktop validation is still required.

Use [references/validation-checklist.md](references/validation-checklist.md) before reporting success.

## References

- [references/gabarit-contract.md](references/gabarit-contract.md): required gabarit structure and known paths.
- [references/package-members.md](references/package-members.md): PBIT/PBIX ZIP members, encodings, and parseability.
- [references/operations-scope.md](references/operations-scope.md): allowed, experimental, and forbidden operations.
- [references/validation-checklist.md](references/validation-checklist.md): verification steps and proof required after a patch.
- [references/exploration-findings.md](references/exploration-findings.md): evidence from temporary gabarit and absenteeism manipulation probes.

## Output Contract

When finishing a PBIT/PBIX operation, report:

- Source artifact and temporary output artifact.
- Whether the file matched the gabarit contract.
- Members inspected and members patched.
- Exact operation class: allowed, experimental, forbidden, or Desktop-required.
- Validation evidence, including parse results and changed values.
- Whether Power BI Desktop validation was performed.
