#!/usr/bin/env python3
"""Apply allowed scalar/layout patches to a gabarit-style PBIT copy."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path
from typing import Any

from inspect_pbit import visual_stamps


REQUIRED_MEMBERS = {
    "DataModelSchema",
    "Report/Layout",
    "UnappliedChanges",
    "Version",
    "[Content_Types].xml",
    "Settings",
    "Metadata",
    "SecurityBindings",
}


MAIN_JSON_MEMBERS = {"DataModelSchema", "Report/Layout", "UnappliedChanges"}


def decode_json_bytes(raw: bytes) -> tuple[str, str]:
    for encoding in ("utf-16-le", "utf-8-sig", "utf-8"):
        try:
            text = raw.decode(encoding)
        except UnicodeDecodeError:
            continue
        if text.lstrip().startswith(("{", "[")):
            return text, encoding
    raise ValueError("member is not recognized JSON")


def loads_json(raw: bytes) -> Any:
    text, _ = decode_json_bytes(raw)
    return json.loads(text)


def dumps_main_json(obj: Any) -> bytes:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode(
        "utf-16-le"
    )


def parse_nested(value: Any) -> Any:
    if isinstance(value, str) and value.strip():
        return json.loads(value)
    return value


def stringify_nested(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def patch_suffix(model_schema: dict[str, Any], suffix: str) -> int:
    changed = 0
    for table in model_schema.get("model", {}).get("tables", []):
        if table.get("name") != "Suffixe du schéma":
            continue
        for partition in table.get("partitions", []):
            source = partition.get("source", {})
            expression = source.get("expression")
            if isinstance(expression, list):
                new_expression = []
                for line in expression:
                    if isinstance(line, str) and 'Source = "' in line:
                        old_line = line
                        line = re.sub(r'Source = "[^"]+"', f'Source = "{suffix}"', line)
                        changed += int(line != old_line)
                    new_expression.append(line)
                source["expression"] = new_expression
    return changed


def patch_table_name(model_schema: dict[str, Any], table_name: str) -> int:
    changed = 0
    for table in model_schema.get("model", {}).get("tables", []):
        if table.get("name") != "table":
            continue
        for partition in table.get("partitions", []):
            source = partition.get("source", {})
            expression = source.get("expression")
            if isinstance(expression, list):
                new_expression = []
                for line in expression:
                    if isinstance(line, str) and "NOM_TABLE" in line:
                        old_line = line
                        line = re.sub(
                            r'NOM_TABLE = "[^"]+"', f'NOM_TABLE = "{table_name}"', line
                        )
                        changed += int(line != old_line)
                    new_expression.append(line)
                source["expression"] = new_expression
    return changed


def patch_unapplied_changes(
    uc: dict[str, Any], suffix: str | None, table_name: str | None
) -> int:
    changed = 0
    for query in uc.get("queries", []):
        name = query.get("name")
        if suffix and name == "Suffixe du schéma":
            text = query.get("text", [])
            new_text = []
            for line in text:
                if isinstance(line, str) and 'Source = "' in line:
                    old_line = line
                    line = re.sub(r'Source = "[^"]+"', f'Source = "{suffix}"', line)
                    changed += int(line != old_line)
                new_text.append(line)
            query["text"] = new_text
        if table_name and name == "table":
            text = query.get("text", [])
            new_text = []
            for line in text:
                if isinstance(line, str) and "NOM_TABLE" in line:
                    old_line = line
                    line = re.sub(
                        r'NOM_TABLE = "[^"]+"', f'NOM_TABLE = "{table_name}"', line
                    )
                    changed += int(line != old_line)
                new_text.append(line)
            query["text"] = new_text
    return changed


def set_position(
    container: dict[str, Any], config: dict[str, Any], dx: float, dy: float
) -> None:
    position = (config.get("layouts") or [{}])[0].setdefault("position", {})
    for key, delta in (("x", dx), ("y", dy)):
        current = position.get(key, container.get(key, 0))
        position[key] = current + delta
        if key in container:
            container[key] = container[key] + delta


def text_literal(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def replace_text_in_visual(config: dict[str, Any], old: str, new: str) -> int:
    single = config.get("singleVisual") or {}
    changed = 0
    for obj in single.get("objects", {}).get("general", []):
        paragraphs = obj.get("properties", {}).get("paragraphs", [])
        for paragraph in paragraphs:
            for run in paragraph.get("textRuns", []):
                value = run.get("value")
                if isinstance(value, str) and old in value:
                    run["value"] = value.replace(old, new)
                    changed += 1
    for obj in single.get("objects", {}).get("text", []):
        literal = (
            obj.get("properties", {}).get("text", {}).get("expr", {}).get("Literal", {})
        )
        if literal.get("Value") == text_literal(old):
            literal["Value"] = text_literal(new)
            changed += 1
    return changed


def patch_stamper_filter(container: dict[str, Any], dashboard: str) -> int:
    filters = parse_nested(container.get("filters"))
    query = parse_nested(container.get("query"))
    changed = 0
    for literal in visual_stamps(filters, query):
        if literal["Value"] != f"'{dashboard}'":
            literal["Value"] = f"'{dashboard}'"
            changed += 1
    if changed:
        for key, value in (("filters", filters), ("query", query)):
            if value:
                container[key] = stringify_nested(value)
    return changed


def patch_layout(
    layout: dict[str, Any],
    replacements: list[tuple[str, str]],
    move_visuals: list[tuple[str, float, float]],
    stamper_dashboard: str | None,
) -> dict[str, int]:
    counts = {"text": 0, "move": 0, "stamper_filter": 0}
    move_by_name = {name: (dx, dy) for name, dx, dy in move_visuals}
    for section in layout.get("sections", []):
        for container in section.get("visualContainers", []):
            try:
                config = parse_nested(container.get("config", {}))
            except Exception:
                continue
            if not isinstance(config, dict):
                continue
            edits = sum(
                replace_text_in_visual(config, old, new) for old, new in replacements
            )
            counts["text"] += edits
            name = config.get("name")
            if name in move_by_name:
                dx, dy = move_by_name[name]
                set_position(container, config, dx, dy)
                counts["move"] += 1
            if edits or name in move_by_name:
                container["config"] = stringify_nested(config)
            if stamper_dashboard:
                counts["stamper_filter"] += patch_stamper_filter(
                    container, stamper_dashboard
                )
    return counts


def validate_contract(names: set[str]) -> None:
    missing = sorted(REQUIRED_MEMBERS - names)
    if missing:
        raise ValueError(f"missing required gabarit members: {missing}")
    if "DataMashup" in names:
        raise ValueError(
            "DataMashup is present; this gabarit patcher refuses DataMashup files"
        )


def parse_replacement(value: str) -> tuple[str, str]:
    if "=" not in value:
        raise argparse.ArgumentTypeError("replacement must be OLD=NEW")
    old, new = value.split("=", 1)
    if not old:
        raise argparse.ArgumentTypeError("replacement OLD side cannot be empty")
    return old, new


def parse_move(value: str) -> tuple[str, float, float]:
    parts = value.split(":")
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("move must be VISUAL_NAME:DX:DY")
    return parts[0], float(parts[1]), float(parts[2])


def replace_tokens_in_json_obj(
    obj: Any, replacements: list[tuple[str, str]]
) -> tuple[Any, dict[str, int]]:
    if not replacements:
        return obj, {}
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    counts: dict[str, int] = {}
    for old, new in replacements:
        count = text.count(old)
        if count:
            text = text.replace(old, new)
            counts[old] = count
    if not counts:
        return obj, counts
    return json.loads(text), counts


def patch(args: argparse.Namespace) -> dict[str, Any]:
    input_path = args.input.resolve()
    output_path = args.output.resolve()
    if input_path == output_path:
        raise ValueError("refusing to edit source PBIT in place")
    if output_path.exists() and not args.force:
        raise ValueError(f"output exists, pass --force to overwrite: {output_path}")

    changes: dict[str, Any] = {
        "DataModelSchema": {},
        "UnappliedChanges": {},
        "Report/Layout": {},
        "token_replacements": {},
    }
    with zipfile.ZipFile(input_path, "r") as zin:
        names = set(zin.namelist())
        validate_contract(names)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(
            output_path, "w", compression=zipfile.ZIP_DEFLATED
        ) as zout:
            for info in zin.infolist():
                data = zin.read(info.filename)
                if info.filename == "DataModelSchema":
                    obj = loads_json(data)
                    if args.dashboard_suffix:
                        changes["DataModelSchema"]["suffix"] = patch_suffix(
                            obj, args.dashboard_suffix
                        )
                    if args.table_name:
                        changes["DataModelSchema"]["table_name"] = patch_table_name(
                            obj, args.table_name
                        )
                elif info.filename == "UnappliedChanges":
                    obj = loads_json(data)
                    changes["UnappliedChanges"]["changed"] = patch_unapplied_changes(
                        obj, args.dashboard_suffix, args.table_name
                    )
                elif info.filename == "Report/Layout":
                    obj = loads_json(data)
                    changes["Report/Layout"] = patch_layout(
                        obj, args.replace_text, args.move_visual, args.stamper_dashboard
                    )
                if info.filename in MAIN_JSON_MEMBERS:
                    obj, token_counts = replace_tokens_in_json_obj(
                        obj, args.replace_token
                    )
                    if token_counts:
                        changes["token_replacements"][info.filename] = token_counts
                    if obj != loads_json(data):
                        data = dumps_main_json(obj)
                zout.writestr(info, data)

    # Reopen and prove basic validity.
    with zipfile.ZipFile(output_path) as zf:
        for member in MAIN_JSON_MEMBERS:
            loads_json(zf.read(member))
        names_after = set(zf.namelist())
    return {
        "input": str(input_path),
        "output": str(output_path),
        "entries_preserved": names == names_after,
        "desktop_import": "untested",
        "changes": changes,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--dashboard-suffix", help='Set Suffixe du schéma, e.g. "_dashboard_demo"'
    )
    parser.add_argument(
        "--table-name", help="Set the gabarit placeholder NOM_TABLE value"
    )
    parser.add_argument(
        "--stamper-dashboard",
        help='Set stamper dashboard filter, e.g. "dashboard_demo"',
    )
    parser.add_argument(
        "--replace-text",
        action="append",
        default=[],
        type=parse_replacement,
        metavar="OLD=NEW",
        help="Replace text in existing textbox/shape title literals",
    )
    parser.add_argument(
        "--move-visual",
        action="append",
        default=[],
        type=parse_move,
        metavar="VISUAL_NAME:DX:DY",
        help="Move existing visual by config.name",
    )
    parser.add_argument(
        "--replace-token",
        action="append",
        default=[],
        type=parse_replacement,
        metavar="OLD=NEW",
        help="Replace a known stale token inside parsed JSON members only",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite output path")
    args = parser.parse_args()

    try:
        result = patch(args)
    except Exception as exc:
        print(f"error: {exc}")
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
