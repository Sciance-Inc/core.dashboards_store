#!/usr/bin/env python3
"""Inspect a Power BI PBIT/PBIX package without editing it."""

from __future__ import annotations

import argparse
import io
import json
import re
import struct
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any


MAIN_JSON_MEMBERS = {
    "DataModelSchema",
    "Report/Layout",
    "UnappliedChanges",
    "DiagramLayout",
    "Settings",
    "Metadata",
}


def decode_json_bytes(raw: bytes) -> tuple[str, str]:
    for encoding in ("utf-16-le", "utf-8-sig", "utf-8"):
        try:
            text = raw.decode(encoding)
        except UnicodeDecodeError:
            continue
        if text.lstrip().startswith(("{", "[")):
            return text, encoding
    text = raw.decode("latin1", errors="replace")
    return text, "latin1"


def parse_json_member(zf: zipfile.ZipFile, member: str) -> tuple[Any, str]:
    text, encoding = decode_json_bytes(zf.read(member))
    return json.loads(text), encoding


def parse_nested_json(value: Any) -> Any:
    if not isinstance(value, str) or not value.strip():
        return value
    return json.loads(value)


def stamper_literals(query: dict[str, Any]):
    """Yield the dashboard_name literals of a stamper query or filter."""
    aliases = {
        item["Name"]
        for item in query.get("From", [])
        if item.get("Entity") == "stamper"
    }
    for where in query.get("Where", []):
        clause = where.get("Condition", {}).get("In", {})
        for index, expression in enumerate(clause.get("Expressions", [])):
            col = expression.get("Column", {})
            source = col.get("Expression", {}).get("SourceRef", {}).get("Source")
            if source in aliases and col.get("Property") == "dashboard_name":
                for row in clause["Values"]:
                    yield row[index]["Literal"]


def visual_stamps(filters, query):
    for item in filters or []:
        yield from stamper_literals(item.get("filter", {}))
    for command in (query or {}).get("Commands", []):
        yield from stamper_literals(
            command.get("SemanticQueryDataShapeCommand", {}).get("Query", {})
        )


def visual_type(config: dict[str, Any]) -> str:
    single = config.get("singleVisual") or {}
    if "singleVisualGroup" in config:
        return "group"
    return single.get("visualType") or config.get("visualType") or "unknown"


def extract_query_refs(config: dict[str, Any]) -> list[str]:
    text = json.dumps(config, ensure_ascii=False)
    refs = re.findall(r'"queryRef"\s*:\s*"([^"]+)"', text)
    return list(dict.fromkeys(refs))


def inspect_layout(layout: dict[str, Any]) -> dict[str, Any]:
    sections = []
    for section in layout.get("sections", []):
        type_counts: Counter[str] = Counter()
        slicers = []
        cards = []
        textboxes = []
        for index, container in enumerate(section.get("visualContainers", [])):
            try:
                config = parse_nested_json(container.get("config", {}))
            except Exception:
                type_counts["unparseable"] += 1
                continue
            if not isinstance(config, dict):
                type_counts["unknown"] += 1
                continue
            vtype = visual_type(config)
            type_counts[vtype] += 1
            position = (config.get("layouts") or [{}])[0].get("position", {})
            item = {
                "index": index,
                "name": config.get("name"),
                "type": vtype,
                "position": {
                    key: position.get(key, container.get(key))
                    for key in ("x", "y", "z", "width", "height")
                },
                "query_refs": extract_query_refs(config),
            }
            if vtype == "slicer":
                slicers.append(item)
            elif vtype == "card":
                cards.append(item)
            elif vtype == "textbox":
                textboxes.append(item)
        sections.append(
            {
                "name": section.get("name"),
                "displayName": section.get("displayName"),
                "width": section.get("width"),
                "height": section.get("height"),
                "visual_count": len(section.get("visualContainers", [])),
                "visual_types": dict(type_counts.most_common()),
                "slicers": slicers,
                "cards": cards,
                "textboxes": textboxes,
            }
        )
    return {"sections": sections}


def inspect_model(model_schema: dict[str, Any]) -> dict[str, Any]:
    model = model_schema.get("model", model_schema)
    tables = []
    for table in model.get("tables", []):
        tables.append(
            {
                "name": table.get("name"),
                "columns": [column.get("name") for column in table.get("columns", [])],
                "measures": [
                    measure.get("name") for measure in table.get("measures", [])
                ],
                "partition_count": len(table.get("partitions", [])),
            }
        )
    relationships = [
        {
            "fromTable": rel.get("fromTable"),
            "fromColumn": rel.get("fromColumn"),
            "toTable": rel.get("toTable"),
            "toColumn": rel.get("toColumn"),
        }
        for rel in model.get("relationships", [])
    ]
    expressions = [
        expression.get("name") for expression in model.get("expressions", [])
    ]
    return {
        "tables": tables,
        "relationships": relationships,
        "expressions": expressions,
    }


def inspect_datamashup(raw: bytes) -> dict[str, Any]:
    result: dict[str, Any] = {"size": len(raw), "has_embedded_zip": False}
    if len(raw) < 8:
        return result
    prefix, package_len = struct.unpack("<II", raw[:8])
    result["prefix_u32"] = prefix
    result["embedded_zip_length"] = package_len
    embedded = raw[8 : 8 + package_len]
    try:
        with zipfile.ZipFile(io.BytesIO(embedded)) as zf:
            result["has_embedded_zip"] = True
            result["embedded_zip_entries"] = zf.namelist()
    except zipfile.BadZipFile:
        pass
    trailing = raw[8 + package_len :]
    result["trailing_bytes"] = len(trailing)
    return result


def inspect(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {"path": str(path), "members": []}
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        result["members"] = [
            {"name": info.filename, "size": info.file_size} for info in zf.infolist()
        ]
        result["member_names"] = names
        result["json_members"] = {}
        for member in names:
            if member in MAIN_JSON_MEMBERS or member.endswith(".json"):
                try:
                    obj, encoding = parse_json_member(zf, member)
                    result["json_members"][member] = {
                        "encoding": encoding,
                        "top_type": type(obj).__name__,
                    }
                except Exception as exc:  # pragma: no cover - diagnostic path
                    result["json_members"][member] = {"error": repr(exc)}
        if "Report/Layout" in names:
            layout, encoding = parse_json_member(zf, "Report/Layout")
            result["layout"] = inspect_layout(layout)
            result["layout_encoding"] = encoding
        if "DataModelSchema" in names:
            model_schema, encoding = parse_json_member(zf, "DataModelSchema")
            result["model"] = inspect_model(model_schema)
            result["model_encoding"] = encoding
        if "DataMashup" in names:
            result["data_mashup"] = inspect_datamashup(zf.read("DataMashup"))
        dashboard_names = []
        for member in ("Report/Layout", "DataModelSchema", "UnappliedChanges"):
            if member in names:
                text, _ = decode_json_bytes(zf.read(member))
                dashboard_names.extend(re.findall(r"dashboard_[A-Za-z0-9_]+", text))
        result["dashboard_names"] = sorted(set(dashboard_names))
    return result


def compare_packages(baseline: Path, candidate: Path) -> dict[str, Any]:
    with zipfile.ZipFile(baseline) as before, zipfile.ZipFile(candidate) as after:
        old, new = set(before.namelist()), set(after.namelist())
        # Compare ZIP metadata so a large binary PBIX model stays on disk.
        changed = sorted(
            name
            for name in old & new
            if before.getinfo(name).CRC != after.getinfo(name).CRC
            or before.getinfo(name).file_size != after.getinfo(name).file_size
        )
    # This combination reproduced MashupValidationError in Core Efficacite.
    # It flags a Desktop retest, without predicting whether import will succeed.
    return {
        "added": sorted(new - old),
        "removed": sorted(old - new),
        "changed": changed,
        "layout_changed_with_retained_bindings": (
            "Report/Layout" in changed
            and "SecurityBindings" in old & new
            and "SecurityBindings" not in changed
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument(
        "--baseline",
        type=Path,
        help="Compare with the original PBIT before Desktop testing",
    )
    parser.add_argument("--json", action="store_true", help="Emit full JSON summary")
    args = parser.parse_args()

    summary = inspect(args.path)
    if args.baseline:
        summary["comparison"] = compare_packages(args.baseline, args.path)
        summary["desktop_import"] = "untested"
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    print(f"path: {summary['path']}")
    if args.baseline:
        print("comparison:", summary["comparison"])
        print(
            "Desktop import untested. Open the exact candidate in the target Desktop version."
        )
        if summary["comparison"]["layout_changed_with_retained_bindings"]:
            print(
                "Warning: layout changed with retained bindings. Check for MashupValidationError."
            )
    print(f"members: {len(summary['member_names'])}")
    print("dashboard_names:", ", ".join(summary.get("dashboard_names", [])) or "(none)")
    if "layout" in summary:
        print("sections:")
        for section in summary["layout"]["sections"]:
            print(
                f"  - {section['displayName']!r} "
                f"{section['width']}x{section['height']} "
                f"visuals={section['visual_count']} "
                f"types={section['visual_types']}"
            )
    if "model" in summary:
        print("tables:", ", ".join(t["name"] for t in summary["model"]["tables"]))
        print("relationships:", len(summary["model"]["relationships"]))
    if "data_mashup" in summary:
        print("DataMashup:", summary["data_mashup"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
