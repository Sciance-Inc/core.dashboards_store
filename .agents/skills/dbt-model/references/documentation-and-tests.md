# Documentation and Tests

## schema.yml Placement

Every directory containing SQL models owns its own `schema.yml`. Document each direct SQL child once by dbt name. Never document a parent or child directory's model here. Preserve separate `adapters.yml` contracts and externally implemented seed declarations. Put CSV documentation beside the seed in `seeds/**/schema.yml`.

## Model Documentation

At minimum, document:

- Purpose of the table.
- Business grain in words.
- How the table is used when it is a report/filter/helper table.
- Any non-obvious assumptions, such as current-year-only logic, forecast horizon, exclusion rules, or Power BI limitations.

For public/reused surfaces, document every output column:

- Mart facts, dimensions, mappers.
- Seeds and adapters.
- Dashboard `pbi_tables`.
- Any table expected to be overridden in a CSS repo.

Small private staging tables may have lighter column documentation if their grain and tests are obvious from the model description, but do not omit public key fields.

## Tests

Use the repo's `resolution` generic test to encode table grain:

```yaml
tests:
  - resolution:
      combination_of_columns:
        - key_col_1
        - key_col_2
```

Add column tests where they protect a contract:

- `not_null` on required adapter/seed key fields.
- `unique` when a single-column key must be unique.
- `resolution` when the grain is multi-column.

Align the `resolution` keys with:

- the SQL `group by`,
- the report `filter_key` definition,
- the clustered index where practical,
- the downstream Power BI relationship.

## Seeds

Seed contracts should include:

- `name`
- description
- all columns with descriptions
- `not_null` tests for required keys and flags
- schema and tag routing in the matching `seeds` section of `dbt_project.yml`
- `config.column_types`
- intended downstream use: mapping, whitelist, comparable-school group, payment-code selection, threshold, coefficient, or display category
- whether downstream models should `inner join` to filter the perimeter or `left join` to annotate

Examples:

- `seeds/marts/human_resources/schema.yml`
- `seeds/dashboards/educ_serv/predictive_view_aggregated/schema.yml`
- `seeds/dashboards/educ_serv/chronic_absenteeism/schema.yml`
- `seeds/dashboards/human_resources/efficacite/schema.yml`

When adding a non-optional seed, also update `tooling/nightly/dbt/seeds/**` with plausible data so integration builds do not fail.

## Adapters

Adapter contracts should define both:

- `sources`: the relation exposed to the core when implemented by a CSS repo.
- `models`: the expected model, schema, tags, grain, and columns.

The key example is `models/marts/educ_serv/adapters.yml`, where population adapters require:

- `code_perm`
- `id_eco`
- `annee`

Each required adapter column should have a description and `not_null` test. The adapter model should have a `resolution` test on the full expected grain.

When an adapter exists because of CSS-specific business logic, say that explicitly in the description. Document how a CSS repo overrides or implements it and which downstream model consumes it.

## Comments

Use comments for intent, not narration:

- Good: explain why a padding table exists, why a window partition is safe, why a report needs a separate filter table, or why a CSS-level rollup is weighted.
- Avoid comments that restate the SQL expression.
- Put algorithmic explanations in the top Jinja comment when the table would be hard to audit from SQL alone.

## Docs Pages

When a new dashboard, mart, seed, adapter, or configuration surface is added, update `tooling/docs/content/**`:

- dashboard page: deployment, required database/interface, marts, seeds/adapters, dbt_project snippet, RLS notes;
- mart page: mandatory seeds/adapters and implementation paths;
- configuration page only if a new repo-wide convention is introduced.

Docs may contain stale names such as `core.data.store`, `education_services`, or old prefix conventions. Prefer current code paths and mention the mismatch if it matters.
