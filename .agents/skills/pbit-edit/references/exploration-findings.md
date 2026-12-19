# Exploration Findings

These findings come from temporary-copy probes on `reporting/gabarit_tdb/gabarit.pbit` and `reporting/educ_serv/absenteeism/abseenteism.pbit`. No repo PBIT was edited during the probes.

## Gabarit Temporary Probe

Temporary artifacts:

- `/tmp/pbit_probe/gabarit.original.pbit`
- `/tmp/pbit_probe/gabarit.mutated.pbit`
- `/tmp/pbit_probe/gabarit.experimental-duplicate.pbit`
- `/tmp/core_pbit_probe_gabarit.pbit`

The gabarit package was copied to `/tmp`, patched, repacked, reopened, and reparsed successfully.

Tested safe-path changes:

- `DataModelSchema`: changed `Suffixe du schéma` partition expression from `_dashboard_pevr` to a probe dashboard suffix.
- `UnappliedChanges`: changed `queries[name="Suffixe du schéma"].text` from `_dashboard_pevr` to a probe dashboard suffix.
- `Report/Layout`: changed existing textbox text from `Describe the dashoard / vue` to probe text.
- `Report/Layout`: moved an existing slicer by changing its position.
- `Report/Layout`: changed an existing shape title literal.
- `Report/Layout`: changed an existing stamper dashboard filter literal from `dashboard_pevr` to a probe dashboard.

Validation passed at package level:

- ZIP reopen succeeded.
- Main JSON members reparsed.
- Entry count remained stable.
- Page/visual counts remained expected for scalar patches.
- Targeted values were found after patching.

## Experimental Duplication Probe

The probe duplicated an existing textbox visual on a temporary gabarit copy:

- cloned a textbox container;
- changed `config.name`;
- changed position and text;
- repacked and reparsed.

Result:

- ZIP and JSON remained valid.
- Visual count increased from 14 to 15.
- The copied textbox text was present.

Classification:

- Experimental only. It was not opened in Power BI Desktop, so it proves structural plausibility but not production validity.

## Absenteeism Findings

`reporting/educ_serv/absenteeism/abseenteism.pbit` is useful for comparison, but it is a weaker automation target than the gabarit.

Observed differences:

- has `DataMashup`;
- does not have `UnappliedChanges`;
- has 4 report sections and many more visual containers;
- has many report tables and relationships;
- has real dashboard filters and data-bound visuals.

Important consequence:

- The absence of `UnappliedChanges` means query edits may require dealing with `DataMashup`.
- `DataMashup` is a packaged/binary format and must be treated as read-only by this skill.
- When `DataModelSchema` and `DataMashup` disagree on parameter spelling or query details, report the divergence rather than patching blindly.

Temporary absenteeism probe:

- copied source to `/tmp/pbit_absenteeism_probe/abseenteism.original.pbit`;
- wrote surgical copy `/tmp/pbit_absenteeism_probe/abseenteism.modified.pbit`;
- wrote experimental textbox copy `/tmp/pbit_absenteeism_probe/abseenteism.experimental-duplicate-textbox.pbit`.

The probe proved that `DataMashup` can be decoded more deeply on this one file:

- first 8 bytes include an embedded ZIP length;
- embedded ZIP contains `Formulas/Section1.m`;
- trailing bytes also contain escaped M/query text;
- a suffix patch required updating `DataModelSchema`, embedded `Formulas/Section1.m`, trailing `DataMashup` bytes, and the embedded ZIP length.

Classification:

- This is evidence that `DataMashup` edits are possible with bespoke logic.
- It is not a general safe operation for this skill.
- For the gabarit-focused skill, `DataMashup` remains forbidden for automatic patching because the gabarit has `UnappliedChanges` and does not need `DataMashup` rewriting.

Other absenteeism probe results:

- `Report/Layout` textbox helper text changed and reparsed.
- A slicer moved with outer and nested positions synchronized.
- Existing stamper filters changed from `dashboard_absenteeism` to a probe dashboard.
- A duplicated textbox increased section visual count from 31 to 32 and reparsed, but remains experimental without Power BI Desktop validation.
- `filter_key` relationships were detected for `daily_absences_kind_distribution`, `daily_absences_rate`, and `etape_absences_rate` to `filters`.

## Practical Scope

What the evidence supports:

- safe package inventory;
- safe JSON parsing;
- safe scalar patches on known gabarit paths;
- safe movement of existing visuals at JSON level;
- safe replacement of simple existing literal filters;
- structural validation after repack.

What the evidence does not support:

- production-safe creation of visuals or pages;
- production-safe editing of `DataMashup`;
- production-safe model changes;
- guarantee of Power BI Desktop rendering without opening the output in Desktop.

## PBIRS Visual Injection Incident

On 2026-06-02, a Fiche Sante PBIRS PBIT failed to open after hand-injected `Report/Layout` histogram visuals. The package still passed ZIP and JSON validation, but Power BI Desktop for Report Server 2.147 rejected it as corrupted or created by an unrecognized version.

The failure surface was the visual layer, not the dbt tables. The injected chart had stale `dataTransforms` from another dashboard, a missing `parentGroupName`, and mismatched outer versus nested `tabOrder` values. This reinforces the rule that generated visual identity, naming, parent groups, projections, `query`, and `dataTransforms` are Power BI internals.

Operational rule: direct package patching may repair or audit these internals, but new production visuals should be created by Power BI Desktop, PBIP, or pbi-tools. If a manual patch is unavoidable, validate both package structure and internal visual synchronization, then still require Desktop or PBIRS open validation before claiming the report works.
