# Core model conventions

Before creating a file, check the [prefix registry](dashboard-prefixes.yml), the actual Core and CSS `dbt_project.yml` files, the closest `schema.yml` and consumers in both dbt and Power Query. Work from the Core root for these commands. Use the Core development environment (PyYAML, Jinja and sqlfmt).

## Names and physical contracts

Use lower snake_case. The file stem is the dbt node name, the argument to `ref()`, the name under `models:` in the local `schema.yml` and the override key. It must be unique across enabled models. Use the physical alias for SQL consumers and Power Query.

| Directory under models | Example filename | Physical object |
| --- | --- | --- |
| interfaces/gpi | i_gpm_t_eco.sql | Ephemeral by default |
| marts/educ_serv/staging | stg_attendance.sql | stg_attendance |
| marts/educ_serv/dimensions | dim_mapper_schools.sql | dim_mapper_schools |
| dashboards/educ_serv/absenteeism/staging | abstsm_stg_daily_metrics.sql | stg_daily_metrics |
| dashboards/educ_serv/res_epreuves/features | rstep_fact_epreuves_uniques.sql | fact_epreuves_uniques |
| dashboards/human_resources/parametres_rh/dimensions | prmrh_dim_emploi.sql | dim_emploi |
| dashboards/educ_serv/absenteeism/pbi_tables | abstsm_report_filters.sql | report_filters |

For new dashboard models use `<prefix>_<role>_<subject>.sql`. Use `stg` for normalization, `dim` for dimensions, `fact` for facts, `bridge` for crosswalks, `base` for backbones and `report` for imports. Reusable marts omit the dashboard prefix. Interfaces use `i_<source_table>`. Check collisions with other dashboards, especially the shared historical `eff` prefix. Register new prefixes during bootstrap.

Preserve established contracts when modifying or overriding a model. Efficacité already imports names such as `eff_report_perf_ecole` and references `stg_eff_indices_besoin_extension`. Never strip the prefix from an existing physical object or rename an override just to satisfy a new-file rule. For a requested migration, update every ref, YAML key, CSS override, template, affected import and bilingual guide together.

## SQL header and configuration

1. Copy the full text of `tooling/licence/sql-header.txt` at byte zero of each SQL file, including SQL added to the template, fixtures, macros or tests. Add a newline after the closing Jinja comment. The repository checks `tooling/licence/license-checker-config.json`.
2. Document purpose and grain in a short leading Jinja comment. Rephrase comments to avoid apostrophes. Put one literal alias in the SQL cartouche before the query. A dashboard model strips only its registered dashboard prefix. Keep existing index and incremental settings in this block.
3. Put routing in `dbt_project.yml`. Set `+schema: dashboard_<slug>` and `+tags: [<slug>]` under `models.core_dashboards_store.dashboards.<domain>.<slug>`. Inherit the domain tag. Stamp only `pbi_tables` with `+post-hook`. Never put schema or tags in SQL, or assign the model alias through project or schema YAML. Do not hardcode a user prefix or database in a model.

Example after the licence for a new `abstsm_report_school_counts.sql`:

```sql
{# One row per school and school year. #}
{{ config(alias="report_school_counts") }}

select id_eco, annee, count(distinct date_evenement) as nb_jours
from {{ ref("abstsm_stg_daily_metrics") }}
group by id_eco, annee
```

Check the actual grain before choosing an aggregation. For this example the public name is `<prefix>_dashboard_absenteeism.report_school_counts`. In dbt use `ref("abstsm_report_school_counts")`.

## Checks before delivery

- Every SQL directory has its own `schema.yml`. Document only its direct children, their grain, public columns and tests. Include a `resolution` test on the grain when applicable. Keep `adapters.yml` contracts and externally supplied seeds separate.
- Run `sqlfmt <touched SQL paths>`, review the diff, then `sqlfmt --check --diff <same paths>`. Match the pinned sqlfmt and Jinja extra in `.pre-commit-config.yaml`. Render Cookiecutter before formatting generated SQL. Never broadly reformat unrelated models.
- Run `python .agents/skills/dbt-model/scripts/check_models.py models/.../new_model.sql` for new Core SQL. It checks the header, name, local docs, routing, dashboard alias and stamper and runs sqlfmt. For existing legacy models, compare against their actual public contract and explain deviations.
- From the consuming CSS, run `dbt parse --no-partial-parse` with the intended package. Inspect the active node in `target/manifest.json` for the expected package, schema, alias, tags, hooks and parents. Confirm the selection with `dbt ls --select <node>` before a targeted build in an authorized development schema. Verify grain, row counts, tests and dependent reports. Distinguish parse, compilation and execution.
