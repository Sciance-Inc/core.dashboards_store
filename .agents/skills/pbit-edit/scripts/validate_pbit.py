"""Read-only checks for Core PBIT exports. Desktop import must be tested separately."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

from inspect_pbit import (
    MAIN_JSON_MEMBERS,
    compare_packages,
    parse_json_member,
    parse_nested_json,
    visual_stamps,
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return (
        ("\n".join(value) if isinstance(value, list) else value)
        .replace("\r", "")
        .strip()
    )


def inventory(path):
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        require(len(names) == len(archive.namelist()), "duplicate ZIP members")
        require(archive.testzip() is None, "invalid ZIP checksum")
        require(
            {"Version", "[Content_Types].xml", "Report/Layout", "DataModelSchema"}
            <= names,
            "missing Core template member",
        )
        parts = {k: parse_json_member(archive, k)[0] for k in names & MAIN_JSON_MEMBERS}
        layout = parts["Report/Layout"]
        for package in layout.get("resourcePackages", []):
            resource = package["resourcePackage"]
            name = resource["name"]
            for item in resource["items"]:
                base = (
                    f"Report/CustomVisuals/{name}/resources"
                    if item["type"] == 5
                    else f"Report/StaticResources/{name}"
                )
                member = f"{base}/{item['path']}"
                require(member in names, f"missing resource {member}")
                if name == "SharedResources" and member.endswith(".json"):
                    parse_json_member(archive, member)

    model = parts["DataModelSchema"]["model"]
    fields = {}
    queries = {e["name"]: text(e["expression"]) for e in model.get("expressions", [])}
    measures = {}
    for table in model["tables"]:
        name = table["name"]
        require(name not in fields, f"duplicate table {name}")
        fields[name] = {c["name"] for c in table.get("columns", [])}
        for measure in table.get("measures", []):
            measures[name, measure["name"]] = text(measure["expression"])
        for partition in table.get("partitions", []):
            source = partition["source"]
            if source["type"] == "m":
                queries[name] = text(source["expression"])
    relationships = set()
    for rel in model.get("relationships", []):
        edge = tuple(rel[k] for k in ("fromTable", "fromColumn", "toTable", "toColumn"))
        for table, column in (edge[:2], edge[2:]):
            require(
                column in fields.get(table, set()),
                f"unknown relationship endpoint {table}.{column}",
            )
        relationships.add(
            (
                *edge,
                rel.get("isActive", True),
                rel.get("crossFilteringBehavior", "oneDirection"),
            )
        )

    pages, visuals, stamps, bindings = {}, {}, set(), {}
    config = parse_nested_json(layout["config"])
    parse_nested_json(layout.get("filters"))
    for page in layout["sections"]:
        key = page["name"]
        require(key not in pages, f"duplicate page {key}")
        pages[key] = page["displayName"]
        parse_nested_json(page.get("config"))
        parse_nested_json(page.get("filters"))
        for visual in page["visualContainers"]:
            filters = parse_nested_json(visual.get("filters"))
            query = parse_nested_json(visual.get("query"))
            stamps.update(lit["Value"] for lit in visual_stamps(filters, query))
            cfg = parse_nested_json(visual["config"])
            identity = (key, cfg["name"])
            require(identity not in visuals, f"duplicate visual {identity}")
            visuals[identity] = cfg
            bindings[identity] = (
                filters,
                query,
                parse_nested_json(visual.get("dataTransforms")),
            )
            for placement in cfg.get("layouts", []):
                if placement.get("id", 0) != 0:
                    continue
                pos = placement["position"]
                for axis in ("x", "y", "width", "height", "z", "tabOrder"):
                    if axis in pos and axis in visual:
                        require(
                            abs(pos[axis] - visual[axis]) < 0.01,
                            f"{identity} inconsistent {axis}",
                        )
    for (page, name), cfg in visuals.items():
        parent = cfg.get("parentGroupName")
        if parent:
            require(
                "singleVisualGroup" in visuals.get((page, parent), {}),
                f"orphan visual {name}",
            )
    pending = {
        q["name"]: text(q["text"])
        for q in parts.get("UnappliedChanges", {}).get("queries", [])
    }
    return dict(
        pages=pages,
        visuals=visuals,
        stamps=stamps,
        bindings=bindings,
        fields=fields,
        measures=measures,
        relationships=relationships,
        queries=queries,
        pending=pending,
        bookmarks=config.get("bookmarks", []),
    )


def compare(before, after):
    for key in ("pages", "visuals", "bindings", "fields", "measures", "queries"):
        lost = before[key].keys() - after[key].keys()
        require(not lost, f"removed {key}: {sorted(lost)}")
        changes = [k for k in after[key] if before[key].get(k) != after[key][k]]
        if changes:
            print(f"{key} added or changed ({len(changes)}): {changes[:10]}")
    for table, fields in before["fields"].items():
        require(fields <= after["fields"][table], f"removed columns in {table}")
    require(
        before["relationships"] <= after["relationships"],
        "removed or changed relationships",
    )
    require(
        before["bookmarks"] == after["bookmarks"], "bookmark order or state changed"
    )
    for name, expression in before["pending"].items():
        if name in after["pending"] and after["pending"][name] != expression:
            print(f"Review modified pending query: {name}")
        if name not in after["pending"]:
            require(
                after["queries"].get(name) == expression, f"lost pending query {name}"
            )


def check_slicer(report, field, default, pages):
    table, column = field.rsplit(".", 1)
    require(column in report["fields"].get(table, set()), f"unknown field {field}")
    groups = set()
    for label in pages:
        matches = []
        for (page, _), cfg in report["visuals"].items():
            v = cfg.get("singleVisual", {})
            if report["pages"][page] != label or v.get("visualType") != "slicer":
                continue
            values = v.get("projections", {}).get("Values", [])
            if any(item.get("queryRef") == field for item in values):
                matches.append(v)
        require(len(matches) == 1, f"{label}: expected one slicer on {field}")
        slicer = matches[0]
        sync = slicer["syncGroup"]
        require(
            sync["fieldChanges"] and sync["filterChanges"], f"{label}: sync disabled"
        )
        groups.add(sync["groupName"])
        objects = slicer["objects"]
        selection = objects["selection"][0]["properties"]
        require(
            selection["strictSingleSelect"]["expr"]["Literal"]["Value"] == "true",
            f"{label}: single selection disabled",
        )
        query = slicer["prototypeQuery"]
        filt = objects["general"][0]["properties"]["filter"]["filter"]
        clause = filt["Where"][0]["Condition"]["In"]
        for source, expr in [
            (query, query["Select"][0]),
            (filt, clause["Expressions"][0]),
        ]:
            refs = {item["Name"]: item["Entity"] for item in source["From"]}
            col = expr["Column"]
            require(
                refs[col["Expression"]["SourceRef"]["Source"]] == table
                and col["Property"] == column,
                f"{label}: inconsistent slicer binding",
            )
        require(
            clause["Values"] == [[{"Literal": {"Value": f"'{default}'"}}]],
            f"{label}: wrong default",
        )
    require(len(groups) == 1 and all(groups), "different or missing sync groups")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument(
        "--baseline", type=Path, help="Detect regressions against a working export"
    )
    parser.add_argument(
        "--dashboard",
        help="Expected dashboard slug for the Core suffix and SQL aliases",
    )
    parser.add_argument(
        "--manifest", type=Path, help="dbt manifest from an enabled CSS project"
    )
    parser.add_argument(
        "--slicer",
        nargs="+",
        help="TABLE.COLUMN DEFAULT PAGE [PAGE ...] for a synced single-select slicer",
    )
    args = parser.parse_args()
    if args.manifest and not args.dashboard:
        parser.error("--manifest requires --dashboard")
    if args.slicer and len(args.slicer) < 3:
        parser.error("--slicer requires a field, default and at least one page")
    report = inventory(args.candidate)
    print("SHA-256", hashlib.sha256(args.candidate.read_bytes()).hexdigest())
    print({k: len(v) for k, v in report.items()})
    if args.baseline:
        changes = compare_packages(args.baseline, args.candidate)
        print(changes)
        compare(inventory(args.baseline), report)
        if changes["layout_changed_with_retained_bindings"]:
            print(
                "Warning: layout changed with retained bindings. Check for MashupValidationError in Desktop."
            )
    if args.dashboard:
        suffix = "_dashboard_" + args.dashboard
        require(
            f'"{suffix}"' in report["queries"]["Suffixe du schéma"],
            "incorrect schema suffix",
        )
        require("_metadata" in report["queries"]["stamper"], "wrong stamper schema")
        require(
            {"dashboard_name", "table_name", "run_ended_at", "idx"}
            <= report["fields"]["stamper"],
            "incomplete stamper",
        )
        for name in ("Suffixe du schéma", "table"):
            if name in report["pending"] and name in report["queries"]:
                require(
                    report["pending"][name] == report["queries"][name],
                    f"divergent pending query {name}",
                )
        if report["stamps"]:
            require(
                report["stamps"] == {f"'dashboard_{args.dashboard}'"},
                "stale stamper filter or query",
            )
        else:
            print("No literal dashboard filter. Verify the stamper scope in Desktop.")
        if args.manifest:
            models = json.loads(args.manifest.read_text(encoding="utf-8"))[
                "nodes"
            ].values()
            aliases = {
                node["alias"]
                for node in models
                if node["resource_type"] == "model"
                and node["schema"].endswith(suffix)
                and "/pbi_tables/" in node["original_file_path"]
            }
            imports = {
                match[1]
                for query in report["queries"].values()
                for match in re.finditer(r'^\s*NOM_TABLE\s*=\s*"([^"]+)"', query, re.M)
            } - {"stamper"}
            require(imports and aliases, "no matching imports or enabled dbt aliases")
            require(
                imports == aliases,
                f"import only: {imports-aliases}, dbt only: {aliases-imports}",
            )
            print(f"Matched {len(imports)} SQL aliases")
    if args.slicer:
        check_slicer(report, *args.slicer[:2], args.slicer[2:])
    print(
        "Structural checks passed. Desktop import, refresh and rendering remain untested."
    )


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        OSError,
        zipfile.BadZipFile,
    ) as exc:
        sys.exit(f"PBIT check failed: {exc}")
