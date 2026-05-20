from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

from .connector_library import ConnectorLibrary
from .models import CableAssembly


def cable_to_wireviz(cable: CableAssembly, connector_library: ConnectorLibrary | None = None) -> dict[str, Any]:
    connector_library = connector_library or ConnectorLibrary()
    connector_pins: dict[str, set[str]] = defaultdict(set)
    for conductor in cable.conductors:
        connector_pins[conductor.source_ref].add(conductor.source_pin)
        connector_pins[conductor.destination_ref].add(conductor.destination_pin)

    connectors: dict[str, dict[str, Any]] = {}
    for ref in sorted(connector_pins):
        definition = connector_library.get(ref)
        pinlabels = dict(definition.pinlabels) if definition else {}
        for pin in sorted(connector_pins[ref], key=natural_pin_key):
            pinlabels.setdefault(pin, pin)
        entry: dict[str, Any] = {
            "type": definition.connector_type if definition and definition.connector_type else ref,
            "pinlabels": pinlabels,
        }
        if definition and definition.subtype:
            entry["subtype"] = definition.subtype
        if definition and definition.image:
            entry["image"] = str(definition.image)
        connectors[ref] = entry

    colors = [conductor.color or "WH" for conductor in cable.conductors]
    gauge = first_present([conductor.gauge_awg for conductor in cable.conductors])
    cable_entry: dict[str, Any] = {
        "wirecount": len(cable.conductors),
        "colors": colors,
    }
    if gauge:
        cable_entry["gauge"] = f"{gauge} AWG"
    if cable.cable_part_number:
        cable_entry["part"] = cable.cable_part_number
    if cable.cable_spec:
        cable_entry["notes"] = cable.cable_spec

    connections: list[list[dict[str, list[str] | list[int]]]] = []
    for conductor in cable.conductors:
        connections.append(
            [
                {conductor.source_ref: [conductor.source_pin]},
                {cable.label: [conductor.index]},
                {conductor.destination_ref: [conductor.destination_pin]},
            ]
        )

    metadata = {
        "title": cable.label,
        "notes": "Generated from WireConnectionExplorer WIRE_converted.sqlite",
    }
    source_rows = [c.source_row_num for c in cable.conductors if c.source_row_num is not None]
    if source_rows:
        metadata["source_rows"] = source_rows

    return {
        "metadata": metadata,
        "connectors": connectors,
        "cables": {cable.label: cable_entry},
        "connections": connections,
    }


def write_wireviz_yaml(cable: CableAssembly, path: str | Path, connector_library: ConnectorLibrary | None = None) -> None:
    data = cable_to_wireviz(cable, connector_library)
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=False), encoding="utf-8")


def first_present(values: list[int | None]) -> int | None:
    for value in values:
        if value is not None:
            return value
    return None


def natural_pin_key(value: str) -> tuple[int, str]:
    try:
        return (0, f"{int(value):08d}")
    except ValueError:
        return (1, value)
