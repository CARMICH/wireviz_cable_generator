from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class WireConnectionRow:
    connection_id: int | None
    source_row_num: int | None
    source_device_ref: str | None
    source_terminal: str | None
    function_text: str | None
    signal_type: str | None
    cable_label: str | None
    cable_spec: str | None
    cable_part_number: str | None
    wire_label: str | None
    conductor_description: str | None
    wire_part_number: str | None
    wire_color: str | None
    awg: int | None
    endpoint_text: str | None
    endpoint_device_ref: str | None
    endpoint_terminal: str | None
    is_field_connection: bool
    is_no_connection: bool
    review_status: str | None

    @classmethod
    def from_sqlite_row(cls, row: Any) -> "WireConnectionRow":
        return cls(
            connection_id=row["connection_id"],
            source_row_num=row["source_row_num"],
            source_device_ref=clean(row["source_device_ref"]),
            source_terminal=clean(row["source_terminal"]),
            function_text=clean(row["function_text"]),
            signal_type=clean(row["signal_type"]),
            cable_label=clean(row["cable_label"]),
            cable_spec=clean(row["cable_spec"]),
            cable_part_number=clean(row["cable_part_number"]),
            wire_label=clean(row["wire_label"]),
            conductor_description=clean(row["conductor_description"]),
            wire_part_number=clean(row["wire_part_number"]),
            wire_color=clean(row["wire_color"]),
            awg=row["awg"],
            endpoint_text=clean(row["endpoint_text"]),
            endpoint_device_ref=clean(row["endpoint_device_ref"]),
            endpoint_terminal=clean(row["endpoint_terminal"]),
            is_field_connection=bool(row["is_field_connection"]),
            is_no_connection=bool(row["is_no_connection"]),
            review_status=clean(row["review_status"]),
        )


@dataclass(frozen=True)
class ConnectorDefinition:
    ref: str
    connector_type: str | None = None
    subtype: str | None = None
    manufacturer: str | None = None
    part_number: str | None = None
    image: Path | None = None
    pinlabels: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class CableConductor:
    index: int
    source_row_num: int | None
    source_ref: str
    source_pin: str
    destination_ref: str
    destination_pin: str
    color: str | None = None
    gauge_awg: int | None = None
    signal: str | None = None
    function: str | None = None
    wire_label: str | None = None


@dataclass
class CableAssembly:
    label: str
    cable_spec: str | None = None
    cable_part_number: str | None = None
    conductors: list[CableConductor] = field(default_factory=list)
    skipped_rows: list[int] = field(default_factory=list)


@dataclass(frozen=True)
class ValidationMessage:
    severity: str
    code: str
    message: str
    source_row_num: int | None = None


def clean(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None
