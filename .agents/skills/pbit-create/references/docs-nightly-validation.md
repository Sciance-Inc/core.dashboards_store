# Docs, Nightly, and Validation

## Dashboard Docs

Add a page under:

```text
tooling/docs/content/{fr,en}/3.using/4.dashboards/<section>/<n>.<dashboard>.md
```

Follow existing dashboard docs:

- title and short purpose;
- deployment badge/tag;
- required databases/interfaces;
- required marts;
- required seeds or adapters;
- `dbt_project.yml` activation snippet for CSS repos;
- configuration and overriding notes;
- RLS notes and filter table hooks.

Update `tooling/docs/content/{fr,en}/3.using/4.dashboards/1.introduction.md` so the dashboard appears in the catalog.

## Mart Docs

If the dashboard introduces reusable mart contracts, update the relevant mart page:

- `tooling/docs/content/{fr,en}/3.using/6.marts/2.educational-service.md`
- `tooling/docs/content/{fr,en}/3.using/6.marts/3.human-resources.md`

Mention required adapters and seeds, where CSS repos must implement them, and which columns are mandatory.

## Nightly Project

The nightly project lives under `tooling/nightly/dbt` and behaves like a generated CSS repo with broad integration coverage.

When adding a required seed/adapter/model:

- add seed CSVs under `tooling/nightly/dbt/seeds/**`;
- add adapter SQL stubs under `tooling/nightly/dbt/models/**` when needed;
- update nightly vars if a new database variable is required;
- confirm the new model can be selected by existing broad nightly enablement or add explicit config if needed.

The data does not need perfect business realism, but it must satisfy contracts and tests.

## Validation Commands

Generate a CSS in a temporary directory. Install the candidate Core version there, verify the disabled default, then enable the dashboard and its dependencies in that copy. The template's bootstrap analyses reference `i_gpm_t_eco` and `i_pai_tab_lieu_trav`. Enable GPI and Paie for parsing, plus the required marts and interfaces for enabled models and adapters.

Run sqlfmt and the [new model checks](../../dbt-model/references/model-conventions.md) from Core. Run the dbt checks from the consuming CSS with its development profile. Inspect the active manifest node for the expected schema, alias, tags and stamper. Only build on an authorized target.

```bash
sqlfmt --check --diff <touched_sql_files>
dbt parse --no-partial-parse
dbt ls --select tag:<dashboard>
dbt build --select <dashboard_or_models>
```

For template changes, inspect the generated paths and run targeted `rg` checks:

```bash
rg -n "<dashboard>|<prefix>|dashboard_<dashboard>" dbt_project.yml tooling/template tooling/docs models seeds
```

If Fabric/dbt credentials are unavailable, report that `dbt build` was not run and list structural checks performed.
