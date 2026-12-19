"""Start a new Core dashboard without reformatting existing project files."""

import argparse
from pathlib import Path
import re
import shutil
import textwrap

from jinja2 import Template
import yaml


def insert_dashboard(path, domain, slug, entry, template=False):
    """Use YAML line positions, keeping comments and Cookiecutter statements intact."""

    def render(text):
        if not template:
            return text
        return Template(text, keep_trailing_newline=True).render(
            cookiecutter={"css_short_name": "cssXX", "server_ip": "localhost"}
        )

    source = path.read_text(encoding="utf-8")
    rendered = render(source)
    if len(rendered.splitlines()) != len(source.splitlines()):
        raise ValueError(f"{path}: template expansion changes line numbers")
    root = yaml.compose(rendered, Loader=yaml.SafeLoader)
    expected = yaml.safe_load(rendered)
    config = expected
    for name in ("models", "core_dashboards_store", "dashboards", domain):
        if name not in config:
            raise ValueError(f"{path}: missing {name}")
        root = next(value for key, value in root.value if key.value == name)
        config = config[name]
    if slug in config:
        raise ValueError(f"{path}: {slug} already exists")
    config[slug] = entry
    first = next(key for key, _ in root.value if not key.value.startswith("+"))
    lines = source.splitlines(keepends=True)
    block = f"{slug}:\n"
    if template:
        block += "  +enabled: false\n"
    else:
        hook = entry["pbi_tables"]["+post-hook"][0]
        block += f'  +tags: ["{slug}"]\n  +schema: "{entry["+schema"]}"\n'
        block += f'  pbi_tables:\n    +post-hook: ["{hook}"]\n'
    lines.insert(
        first.start_mark.line, textwrap.indent(block, " " * first.start_mark.column)
    )
    result = "".join(lines)
    if yaml.safe_load(render(result)) != expected:
        raise ValueError(f"{path}: unexpected YAML change")
    return result


def create(domain, slug, prefix):
    for value in (domain, slug, prefix):
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*", value) or not isinstance(
            yaml.safe_load(value), str
        ):
            raise ValueError(f"expected a lower snake_case identifier: {value}")
    registry = Path(
        ".agents/skills/dbt-model/references/dashboard-prefixes.yml"
    )
    prefixes = registry.read_text(encoding="utf-8")
    existing = yaml.safe_load(prefixes)
    if slug in existing or prefix in existing.values():
        raise ValueError("dashboard or prefix already registered")
    models = Path("models/dashboards") / domain / slug
    report = Path("reporting") / domain / slug
    if models.exists() or report.exists():
        raise ValueError("dashboard folder already exists")
    base = Path("reporting/gabarit_tdb/gabarit.pbit")
    if not base.is_file():
        raise FileNotFoundError(base)
    project = Path("dbt_project.yml")
    (template,) = Path("tooling/template").glob("*/dbt_project.yml")
    schema = f"dashboard_{slug}"
    hook = "{{ core_dashboards_store.stamp_model('" + schema + "') }}"
    core = insert_dashboard(
        project,
        domain,
        slug,
        {"+tags": [slug], "+schema": schema, "pbi_tables": {"+post-hook": [hook]}},
    )
    css = insert_dashboard(template, domain, slug, {"+enabled": False}, template=True)

    # All checks finish before the first write. The copied gabarit is a starting point.
    report.mkdir(parents=True)
    shutil.copyfile(base, report / f"{slug}.pbit")
    for folder in ("staging", "dimensions", "features", "pbi_tables"):
        (models / folder).mkdir(parents=True)
    project.write_text(core, encoding="utf-8")
    template.write_text(css, encoding="utf-8")
    registry.write_text(prefixes.rstrip() + f"\n{slug}: {prefix}\n", encoding="utf-8")
    print(
        f"Created {models} and {report}. Configure imports, suffix and stamper before delivery."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain")
    parser.add_argument("slug")
    parser.add_argument("prefix")
    args = parser.parse_args()
    create(args.domain, args.slug, args.prefix)
