---
name: pbit-create
description: Create a Core dashboard from reporting/gabarit_tdb/gabarit.pbit. Scaffold the dbt tree, register prefixes, schemas, tags and stamper hooks, and integrate the CSS Cookiecutter template, seed contracts and documentation.
---

# PBIT Create

## Overview

Use this skill for end-to-end bootstrap work in `core.dashboards_store`: creating the core side of a new dashboard, updating the generated CSS repo template, and preserving the parent/child override model.

To install an existing dashboard in a CSS, use [dashboard-install](../dashboard-install/SKILL.md).

The core provides shared ETL and contracts. Each `cssXX.dashboards_store` repo enables resources and customizes business rules through seeds, adapters, and overrides.

## New dashboard workflow

1. Read [dashboard bootstrap](references/dashboard-bootstrap-workflow.md) and the [model conventions](../dbt-model/references/model-conventions.md). Inspect the domain in the two projects and choose a unique slug and unused short prefix. For a CSS-only change, use the template section below.
2. Run [bootstrap_dashboard.py](scripts/bootstrap_dashboard.py) from the Core root with Python, PyYAML and Jinja in the Core dev environment. Supply the actual domain, dashboard slug and prefix in that order. For example, `python .agents/skills/pbit-create/scripts/bootstrap_dashboard.py educ_serv attendance_review attrev`.
3. Check all outputs. The script starts from a byte-for-byte copy of `reporting/gabarit_tdb/gabarit.pbit`, creates `reporting/<domain>/<slug>/<slug>.pbit` and creates `models/dashboards/<domain>/<slug>/{staging,dimensions,features,pbi_tables}`. It registers the prefix, project schema, tags, reporting post-hook and disabled CSS template entry. It refuses collisions. For a new domain, first configure the domain in Core and the template, including the inherited domain tag in Core.
4. Implement the necessary models with `$dbt-model`. Add one local `schema.yml` per SQL directory, grain tests and documented columns. Only populated directories belong in Git. Add required seeds, adapters, fixtures and activation dependencies. Do not leave placeholder models.
5. The initial PBIT copy still has sample bindings. Use `$pbit-edit` on a temporary copy and `$pbit-review` for the [review checklist](../pbit-review/references/pbit-review-checklist.md). Set the suffix, aliases, data sources and stamper filter. Remove stale sample bindings. Test import in Desktop before delivery.
6. Generate a temporary CSS with Cookiecutter. Check the disabled default, activate the dashboard and dependencies in that copy, parse dbt and verify effective aliases, tags, schema and hooks. Run licence, sqlfmt, focused tests and both language documentation checks. Report anything not exercised.

## Core/CSS Template

For repo template or cookiecutter changes, read [references/css-template-and-overrides.md](references/css-template-and-overrides.md).

Key rule: a new mandatory contract in the core must be represented in the CSS template or nightly project. Do not add a required seed/adapter only in the core and leave generated repos unable to run.

## Docs and Nightly

For documentation and integration fixtures, read [references/docs-nightly-validation.md](references/docs-nightly-validation.md).

Every new dashboard should have:

- a deployment guide under `../dashboard-install/references/<slug>.md` linked from its `SKILL.md`, covering activation, seeds, adapters, validation and the PBIT path;
- deployment docs with required interfaces, marts, seeds/adapters, and vars;
- `dbt_project.yml` snippet for CSS activation;
- RLS/filter notes if report tables expose access hooks;
- nightly/template data for required seeds/adapters.

## Output Contract

When finishing bootstrap work, report:

- core dashboard files created or changed;
- `dbt_project.yml` and stamper wiring;
- template and nightly updates;
- docs page/index updates;
- seed/adapter/override contracts introduced;
- validation run or reason validation was skipped.
