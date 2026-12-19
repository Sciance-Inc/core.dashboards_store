"""Check new Core models from the Core root. Requires the Core dev environment."""

import argparse
from pathlib import Path
import re
import subprocess

from jinja2 import Environment, nodes
import yaml


PREFIXES = Path(__file__).resolve().parents[1] / "references/dashboard-prefixes.yml"
ROLES = {
    "staging": ("stg_", "bridge_", "base_"),
    "features": ("fact_", "bridge_", "base_"),
    "dimensions": ("dim_",),
    "pbi_tables": ("report_",),
}


def check_model(path, project, prefixes, header):
    sql = path.read_text(encoding="utf-8")
    if not sql.startswith(header):
        yield "missing or altered tooling/licence/sql-header.txt"
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*", path.stem):
        yield "expected lower snake_case"

    scope = project["models"]["core_dashboards_store"]
    for part in path.with_suffix("").parts[1:]:
        if not isinstance(scope, dict):
            break
        scope = scope.get(part)
        if isinstance(scope, dict) and "+alias" in scope:
            yield "remove +alias from dbt_project.yml and use the SQL config"

    schema = path.with_name("schema.yml")
    docs = yaml.safe_load(schema.read_text(encoding="utf-8")) if schema.exists() else {}
    entries = [m for m in (docs or {}).get("models", []) if m["name"] == path.stem]
    if len(entries) != 1 or not entries[0].get("description"):
        yield "expected one description under the model name in the adjacent schema.yml"
    for entry in entries:
        misplaced = set(entry.get("config", {})) & {"alias", "schema", "tags"}
        if misplaced:
            yield f"move {sorted(misplaced)} out of schema.yml"

    tree = Environment(extensions=["jinja2.ext.do"]).parse(sql)
    calls = [
        c
        for c in tree.find_all(nodes.Call)
        if isinstance(c.node, nodes.Name) and c.node.name == "config"
    ]
    options = {kw.key: kw.value for call in calls for kw in call.kwargs}
    if any(c.args or c.dyn_kwargs for c in calls):
        yield "use explicit config keywords so routing can be verified"
    if {"schema", "tags"} & options.keys():
        yield "move schema and tags to dbt_project.yml"
    if "alias" in options and not isinstance(options["alias"], nodes.Const):
        yield "use a literal physical alias"

    _, layer, *parts = path.parts
    if layer == "interfaces":
        if not path.stem.startswith("i_"):
            yield "interface names start with i_"
        return
    if layer == "marts":
        if (
            len(parts) >= 3
            and parts[1] in ROLES
            and not path.stem.startswith(ROLES[parts[1]])
        ):
            yield f"expected a {ROLES[parts[1]]} prefix"
        return
    if layer != "dashboards":
        return
    if len(parts) < 4 or parts[2] not in ROLES:
        yield "expected dashboards/<domain>/<dashboard>/<layer>/..."
        return
    domain, slug, folder = parts[:3]
    prefix = prefixes.get(slug)
    if not prefix or not path.stem.startswith(prefix + "_"):
        yield f"check dashboard-prefixes.yml for {slug} (prefix: {prefix})"
    else:
        alias = path.stem[len(prefix) + 1 :]
        if not alias.startswith(ROLES[folder]):
            yield f"expected {prefix}_ followed by one of {ROLES[folder]}"
        if getattr(options.get("alias"), "value", None) != alias:
            yield f'expected config(alias="{alias}")'
        if len(calls) != 1 or not re.match(
            r"^(?:\s*\{#.*?#\})*\s*\{\{\s*config\s*\(", sql, re.S
        ):
            yield "place one config block after the licence and purpose comments"

    domain_config = project["models"]["core_dashboards_store"]["dashboards"].get(
        domain, {}
    )
    if domain not in domain_config.get("+tags", []):
        yield f"missing domain tag for {domain}"
    config = domain_config.get(slug) or {}
    if config.get("+schema") != f"dashboard_{slug}" or slug not in config.get(
        "+tags", []
    ):
        yield f"check +schema and +tags for {domain}.{slug} in dbt_project.yml"
    stamp = f"core_dashboards_store.stamp_model('dashboard_{slug}')"
    hooks = config.get("pbi_tables", {}).get("+post-hook", [])
    if stamp not in str(hooks).replace('"', "'"):
        yield f"missing pbi_tables +post-hook for {slug}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="+", type=Path)
    args = parser.parse_args()
    project = yaml.safe_load(Path("dbt_project.yml").read_text(encoding="utf-8"))
    header = Path("tooling/licence/sql-header.txt").read_text(encoding="utf-8").rstrip()
    prefixes = yaml.safe_load(PREFIXES.read_text(encoding="utf-8"))
    errors = []
    for path in args.models:
        if path.parts[0] != "models" or ".." in path.parts or path.suffix != ".sql":
            parser.error(f"pass paths relative to Core under models/: {path}")
        if sum(1 for _ in Path("models").rglob(path.name)) > 1:
            errors.append(f"{path}: duplicate dbt model name")
        errors.extend(
            f"{path}: {msg}" for msg in check_model(path, project, prefixes, header)
        )
    if errors:
        raise SystemExit("\n".join(errors))
    return subprocess.call(
        ["sqlfmt", "--single-process", "--check", "--diff", *args.models]
    )


if __name__ == "__main__":
    raise SystemExit(main())
