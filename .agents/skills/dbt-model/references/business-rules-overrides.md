# Business Rules, Seeds, Adapters, and Overrides

## Central Rule

`core.dashboards_store` must stay reusable across multiple CSS repos. Overriding is the central architecture mechanism for that reuse. If a rule can vary by CSS, do not hard-code it inside a core reporting query. Define a contract and let the CSS override or populate it.

Typical CSS-specific rules:

- identifying comparable schools;
- creating school groups or paired workplaces/schools;
- selecting payment codes, pay categories, or job categories;
- choosing predictive models to include;
- mapping employment status, engagement status, active, retired, or leave flags;
- defining student populations;
- excluding absence/lateness reasons;
- defining brackets, thresholds, coefficients, or display categories.

## Mechanisms

Use the lightest extension mechanism that preserves CSS autonomy:

1. Seed: use for tabular configuration, mappings, whitelists, thresholds, category definitions, payment-code lists, comparable-school identification, school groups, and school/workplace mappings.
2. Adapter: use for CSS-specific SQL extraction or logic, especially when raw systems differ or a population must be identified through joins.
3. Model override: use when a CSS needs to replace a core implementation. The CSS creates a model at the same path/name and disables the core model in its `dbt_project.yml`.

The core should document the contract. The CSS should provide the data or SQL.

## Join Pattern

After defining the seed or adapter, downstream logic should apply it explicitly:

- Use `inner join` when the configuration defines the admissible perimeter. Examples: selected payment codes, comparable schools, school groups, selected models, active statuses, and valid student populations.
- Use `left join` plus a named flag when excluded rows must remain visible for QA, debug, or reporting.
- Keep join keys obvious and test them through `resolution`, `not_null`, and, when appropriate, `unique`.
- Keep configuration/friendly label joins out of low-level staging tables unless the staging table's whole purpose is to normalize that configuration. Let facts or filter tables consume the configured perimeter.

Avoid large `case when code in (...)` blocks in core models when the list is business-managed.

## Existing Examples

Predictive model selection:

- Seed contract: `seeds/dashboards/educ_serv/predictive_view_aggregated/schema.yml`
- Interfaces join the seed whitelist: `models/interfaces/prodrome/i_core_models_reporting_probabilities.sql` and `i_core_models_reporting_shap.sql`
- Pattern: model/target selection lives in a seed, not in hard-coded SQL.

Human resources status rules:

- Seed contract: `seeds/marts/human_resources/schema.yml`
- `etat_empl` defines active, retired, leave, and validity flags.
- `stat_eng` defines regular engagement and validity.
- Mart tables filter through dimensions derived from these seeds, for example active jobs in `fact_activity_yearly`.

Education service populations:

- Adapter contract: `models/marts/educ_serv/adapters.yml`
- Required columns: `code_perm`, `id_eco`, `annee`.
- Consolidation: `models/marts/educ_serv/staging/populations/stg_populations_fgj.sql`
- Optional custom populations go through `custom_fgj_populations.sql`, which is intentionally overrideable.

Efficacite dashboard configuration:

- Seeds under `seeds/dashboards/human_resources/efficacite/` encode employment categories, reporting configuration, coefficients, and GPI/Paie mapping.
- `eff_dim_categorie.sql` has explicit override behavior for personalized employment categories.
- Tables such as `eff_fact_eleve_fgj.sql`, `stg_paiement_history.sql`, and `eff_fact_perf_ecole.sql` propagate `lieu_jumele` and `annee`, then filter comparable schools and aligned perimeters through configuration joins.

Absence/lateness inclusion:

- The chronic absenteeism docs describe overriding `models/marts/educ_serv/staging/absences/stg_dim_absences_retards_inclusion.sql`.
- This is a model override pattern for CSS-specific absence reason categorization.

## Documentation Requirements

For every new business-rule contract, document:

- who populates it: core default, CSS seed, CSS adapter, or CSS override;
- required columns and types;
- grain and `resolution` keys;
- whether the downstream join is an `inner join` filter or a `left join` annotation;
- default behavior if no CSS customization is provided;
- nightly/template data needed to keep integration builds green.

## Template and Nightly

When adding a mandatory seed or adapter:

- add or update the matching `tooling/template/**` CSV or SQL stub;
- add or update `tooling/nightly/dbt/**` data/stub so nightly can build;
- add a docs page section explaining how a CSS customizes it;
- keep the core default minimal and generic.
