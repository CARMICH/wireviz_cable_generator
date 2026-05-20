from __future__ import annotations

import argparse
from pathlib import Path

from .builder import CableBuilder
from .connector_library import ConnectorLibrary
from .db import WireExplorerDatabase
from .render import render_wireviz
from .report import safe_name, write_reports
from .wireviz_yaml import write_wireviz_yaml


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="wireviz-cables")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list-cables", help="List labeled cables in a WireConnectionExplorer database")
    list_parser.add_argument("--db", required=True)
    list_parser.add_argument("--include-blank", action="store_true")

    inspect_parser = subparsers.add_parser("inspect-cable", help="Show source rows for one cable")
    inspect_parser.add_argument("--db", required=True)
    inspect_parser.add_argument("--cable", required=True)

    generate_parser = subparsers.add_parser("generate", help="Generate WireViz YAML and reports for one cable")
    add_generate_args(generate_parser)
    generate_parser.add_argument("--cable", required=True)

    generate_all_parser = subparsers.add_parser("generate-all", help="Generate WireViz YAML and reports for all labeled cables")
    add_generate_args(generate_all_parser)

    args = parser.parse_args(argv)
    db = WireExplorerDatabase(args.db)

    if args.command == "list-cables":
        for label, count in db.list_cables(include_blank=args.include_blank):
            print(f"{label}\t{count}")
        return 0

    if args.command == "inspect-cable":
        rows = db.load_cable_rows(args.cable)
        for row in rows:
            print(
                f"row={row.source_row_num} {row.source_device_ref}:{row.source_terminal} -> "
                f"{row.endpoint_device_ref}:{row.endpoint_terminal} color={row.wire_color or ''} "
                f"function={row.function_text or ''}"
            )
        return 0

    if args.command == "generate":
        return generate_one(db, args.cable, args.connectors, args.out, args.no_render)

    if args.command == "generate-all":
        labels = [label for label, _ in db.list_cables(include_blank=False)]
        status = 0
        for label in labels:
            status = max(status, generate_one(db, label, args.connectors, args.out, args.no_render))
        return status

    parser.error(f"Unknown command: {args.command}")
    return 2


def add_generate_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--db", required=True)
    parser.add_argument("--connectors")
    parser.add_argument("--out", required=True)
    parser.add_argument("--no-render", action="store_true", help="Write YAML/reports only; do not invoke wireviz")


def generate_one(db: WireExplorerDatabase, cable_label: str, connector_path: str | None, out: str, no_render: bool) -> int:
    library = ConnectorLibrary.load(connector_path)
    rows = db.load_cable_rows(cable_label)
    builder = CableBuilder(library)
    cable, messages = builder.build(cable_label, rows)

    out_path = Path(out)
    yaml_path = out_path / "yaml" / f"{safe_name(cable.label)}.yml"
    write_wireviz_yaml(cable, yaml_path, library)
    write_reports(cable, messages, out_path / "reports")

    render_warnings: list[str] = []
    if not no_render:
        render_warnings = render_wireviz(yaml_path, out_path / "svg", out_path / "html")

    warning_count = len([message for message in messages if message.severity == "warning"]) + len(render_warnings)
    error_count = len([message for message in messages if message.severity == "error"])
    print(f"{cable.label}: wrote {yaml_path} ({len(cable.conductors)} conductors, {warning_count} warnings, {error_count} errors)")
    for warning in render_warnings:
        print(f"warning: {warning}")
    return 1 if error_count else 0
