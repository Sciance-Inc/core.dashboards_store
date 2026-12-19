# CSS Template and Overrides

## Two-Repo Model

The repo uses a parent/child model:

- `core.dashboards_store`: shared ETL, contracts, docs, PBIT templates.
- `cssXX.dashboards_store`: CSS-specific config, database variables, seeds, adapters, and model overrides.

New core features should be bootstrappable by generated CSS repos. Do not add a required core contract without updating the template or nightly fixtures.

## Cookiecutter Template

Template root:

```text
tooling/template/
  cookiecutter.json
  {{ cookiecutter.css_short_name + '.dashboards_store' }}/
    dbt_project.yml
    packages.yml
    profiles-sample.yml
    readme.md
    models/
    seeds/
    analyses/bootstrap/
    depechecode/
```

`cookiecutter.json` currently prompts for:

- `author`
- `css_short_name`
- `server_ip`
- `server_port`

## Template dbt_project.yml

When a new dashboard is added to the core, add a disabled node under:

```yaml
models:
  core_dashboards_store:
    dashboards:
      <domain>:
        <dashboard>:
          +enabled: False
```

Add required interfaces and marts only if the template lacks the relevant family. Existing interfaces include `paie`, `gpi`, `jade`, and `prodrome`.

Keep `vars.is_context_core: false` in CSS template repos. This is what makes core contracts resolve to local refs rather than core sources.

## Seeds in Template

If the dashboard or mart requires seed data:

- add a CSV under the same logical path in `tooling/template/**/seeds/**`;
- include plausible placeholder rows when the generated repo must build;
- document required edits in the generated `readme.md` or the dashboard docs;
- keep column names and types aligned with the core `seeds/**/schema.yml`.

Watch for historical path typos such as `human_ressources`; prefer current core spelling `human_resources` for new work unless compatibility requires otherwise.

## Adapter Stubs

If a new dashboard or mart requires a CSS adapter:

- define the contract in core `models/**/adapters.yml`;
- add a stub or example under `tooling/template/**/models/**`;
- include only generic logic in the core default;
- document the CSS implementation path.

Good examples:

- `models/marts/educ_serv/adapters.yml` for population contracts;
- `tooling/template/**/models/dashboards/org_scolaire/anomalies/staging/anml_stg_population.sql` for a dashboard adapter stub.

## Overrides

Model overriding is central:

1. A CSS repo creates a model with the same intended contract.
2. The CSS repo disables the core model in its `dbt_project.yml`.
3. Downstream core models consume the CSS version through `ref(...)` or `source_or_ref(...)`.

Use overrides when a seed is not expressive enough and an adapter is not the right abstraction.

## Business Rules

CSS-specific business rules belong in:

- seeds for lists, mappings, groups, thresholds, comparable-school configuration, selected payment codes, coefficients;
- adapters for SQL-derived populations or source-specific logic;
- overrides for full replacements.

After bootstrap, the generated repo should make these customization points discoverable.

## Linked skills

Keep the skill sources in Core under `.agents/skills`. The generated CSS contains an `AGENTS.md` and an optional [installation command](../../../../tooling/install_skills.md). Links in the CSS are local and ignored by Git. Test the installer from a generated CSS after installing a Core version containing these skills. Do not copy the skill sources into Cookiecutter or add installation to the dbt runtime.
