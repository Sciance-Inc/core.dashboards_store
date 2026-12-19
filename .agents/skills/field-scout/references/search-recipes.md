# Search Recipes

## Fast Inventory

From a CSS checkout, search the local models and seeds first, then repeat the search in the installed Core package. Check which override is active. Search both descriptions and identifiers, including accented spellings.

```bash
rg -in 'école|ecole|school|eco_off' models seeds -g '*.yml' -g '*.sql'
```

List candidate files:

```bash
rg --files models/marts models/dashboards models/interfaces seeds | rg '<domain>|<metric>|<field>|<dashboard>'
```

Find model references:

```bash
rg -n 'ref\("<model>"\)|source_or_ref|generate_surrogate_key|filter_key' models seeds macros
```

Find source database usage:

```bash
rg -n 'database_gpi|database_paie|database_jade|database_prodrome' models/interfaces models/dashboards models/marts
```

Find fields:

```bash
rg -n '\b(code_perm|fiche|id_eco|eco|annee|school_year|matr|ref_empl|lieu_trav|corp_empl|filter_key)\b' models seeds
```

## Business Rule Search

Before hard-coding a rule, search configuration:

```bash
rg -n 'comparable|comparabilite|lieu_jumele|payment|paiement|code|categorie|category|include|exclude|inclusion|mapping|configuration|valid_from|valid_until' models seeds tooling/docs/content
```

Then inspect:

- `seeds/**/schema.yml`
- `models/**/adapters.yml`
- `tooling/template/**/seeds/**`
- `tooling/nightly/dbt/**`

## Dashboard Dependency Search

Use `dbt_project.yml` first:

```bash
rg -n '<dashboard>|dashboard_<dashboard>|<domain>' dbt_project.yml tooling/template tooling/docs/content
```

Then read:

- `models/dashboards/<domain>/<dashboard>/<layer>/schema.yml`
- `models/dashboards/<domain>/<dashboard>/pbi_tables/**`
- the matching docs page in `tooling/docs/content/{fr,en}/3.using/4.dashboards/**`

## Reference implementations

Use Hugo Juhel's implementations as a guide when choosing join keys, locating reusable facts and tracing fields into reporting tables. Start with the closest example below.

- `models/dashboards/educ_serv/absenteeism/**`
- `models/dashboards/educ_serv/chronic_absenteeism/**`
- `models/dashboards/educ_serv/predictive_view_aggregated/**`
- `models/dashboards/human_resources/retirement/**`
- `models/marts/educ_serv/dimensions/dim_mapper_schools.sql`
- `models/marts/human_resources/dimensions/mappers/**`
