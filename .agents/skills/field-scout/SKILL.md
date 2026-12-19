---
name: field-scout
description: Find fields in Dashboard Store by French or English business term, abbreviation or SQL column. Use for questions like « où trouver le code école, le matricule ou le rang IMSE ? », source tracing, join keys, grain and reporting filters in Core or a CSS project.
---

# Field Scout

Start with the [field dictionary](references/field-dictionary.md). Look up the business term or SQL name, then verify the projection and joins in the installed Core revision and any CSS override. For a missing term, use the [search recipes](references/search-recipes.md). A column in a join or comment may be absent from the final output.

Prefer marts and dimensions over raw interfaces when they already expose the needed grain. Use interfaces to understand source lineage, not as the default join target for reporting code.

## Search Workflow

1. Identify the domain: `educ_serv`, `human_resources`, predictive/prodrome, or dashboard-specific.
2. Read `dbt_project.yml` for enabled family, schema, tags, and dashboard location.
3. Read the dashboard or mart docs under `tooling/docs/content/**` for required interfaces, seeds, adapters, vars, and RLS notes.
4. Search the code for the metric noun and expected identifiers with `rg`.
5. Start from reusable backbones:
   - education: `spine`, `fact_yearly_student`, `dim_mapper_schools`, `dim_eleve`;
   - HR: `dim_employees`, `stg_activity_history`, `fact_activity_yearly`, `fact_activity_current`, mappers;
   - predictive: `i_core_models_reporting_probabilities`, `i_core_models_reporting_shap`, `spine`, `dim_mapper_schools`;
   - reporting: dashboard `report_filters` and `filter_key` definitions.
6. Trace upstream and downstream joins. Check uniqueness on the proposed keys before aggregating.
7. Check seeds/adapters before declaring a rule hard-coded. Business rules often live in configuration tables and are applied by joins.
8. Return a field map: tables, fields, join keys, grain, filters, relevant seeds/adapters, and caveats.

## Business Rule Scout

If the metric depends on comparable schools, school groups, payment-code selection, population logic, predictive-model inclusion, or status mappings, inspect seeds/adapters before SQL facts. In this repo those rules are usually configuration contracts consumed by `inner join` filters, not literals embedded in natural tables.

## Power BI Boundary

When scouting fields for a metric, look for SQL tables that already compute the metric, aggregation, rollup, cube, or comparison. Power BI should mostly display prepared data. If no existing table computes it, propose a SQL/dbt backbone or `pbi_tables` addition rather than a DAX-heavy solution.

## Domain References

- [references/educ-serv-backbones.md](references/educ-serv-backbones.md): student, school, population, absence, grade, and predictive education patterns.
- [references/human-resources-backbones.md](references/human-resources-backbones.md): employee, activity, retirement, payment, workplace, and `efficacite` configuration patterns.
- [references/reporting-filter-patterns.md](references/reporting-filter-patterns.md): Power BI filter tables, `filter_key`, RLS hooks, aliases, and report grains.
- [Search recipes](references/search-recipes.md) for tracing fields and finding reference implementations by Hugo Juhel.

If a requested field name such as `sk_eleve` or `cod_eco` does not appear in current code, say so and map it to the actual repo identifiers when evidence supports the mapping.

## Output Contract

Return:

- recommended backbone table;
- fields to propagate;
- join path from source to mart to dashboard;
- required seeds/adapters/overrides;
- filter/RLS keys to preserve;
- exact paths and line references;
- risks, stale docs, or missing schema docs.
