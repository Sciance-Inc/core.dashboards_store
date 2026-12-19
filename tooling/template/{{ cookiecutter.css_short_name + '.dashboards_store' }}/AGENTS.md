# CSS Dashboard Store

Use the Core skills matching the package installed in this CSS. For optional local installation, run `dbt deps` and then `python dbt_packages/core_dashboards_store/tooling/install_skills.py` from this directory. See the [Core installation guide](https://github.com/Sciance-Inc/core.dashboards_store/blob/develop/tooling/install_skills.md) for existing projects or older pins.

Use `$dashboard-install` to deploy an existing dashboard, prepare CSS seeds and adapters, and validate the installation. Use `$field-scout` for field discovery and `$dbt-model` for models. Use `$pbit-create`, `$pbit-edit` and `$pbit-review` for Power BI templates. Keep CSS changes in this project. Files under `dbt_packages` are replaced by dbt. Respect local activation, source contracts and overrides. Confirm the target database and schema before building.
