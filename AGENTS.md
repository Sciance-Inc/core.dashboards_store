# Dashboard Store

Use the versioned skills under [.agents/skills](.agents/skills) from this checkout.

| Task | Start here |
| --- | --- |
| Find an existing field, grain or join | [field-scout](.agents/skills/field-scout/SKILL.md) |
| Create or review dbt models, seeds and overrides | [dbt-model](.agents/skills/dbt-model/SKILL.md) |
| Install an existing dashboard in a CSS, configure seeds and adapters | [dashboard-install](.agents/skills/dashboard-install/SKILL.md) |
| Create a dashboard from the PBIT gabarit or change the CSS template | [pbit-create](.agents/skills/pbit-create/SKILL.md) |
| Design or review pages, imports, filters and measures | [pbit-review](.agents/skills/pbit-review/SKILL.md) |
| Inspect, modify or validate a PBIT package | [pbit-edit](.agents/skills/pbit-edit/SKILL.md) |

Use the [model conventions](.agents/skills/dbt-model/references/model-conventions.md) for every new model. Put schema and tags in `dbt_project.yml`, physical aliases in the SQL `config()` and model documentation in the same directory as the SQL. Check the Core licence header and sqlfmt on touched SQL.

Start new reports from `reporting/gabarit_tdb/gabarit.pbit`. Review the [Power BI conventions](.agents/skills/pbit-review/references/pbit-review-checklist.md) and validate the final file in the intended Desktop build. Keep credentials, data-bearing PBIX files and temporary exports out of Git.

Run dbt from the consuming CSS project with the intended Core revision installed. Confirm the selected nodes, target and schema before a build. For an existing CSS, follow the [installation instructions](tooling/install_skills.md).

When changing these skills, run `python tooling/test_skills.py -v` in the Core development environment. The tests use temporary projects and inspect existing Power BI files read-only.
