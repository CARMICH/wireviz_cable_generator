from __future__ import annotations

from collections import Counter

from .connector_library import ConnectorLibrary
from .models import CableAssembly, CableConductor, ValidationMessage, WireConnectionRow

INVALID_CABLE_LABELS = {"", "?", "TBD", "UNKNOWN"}


class CableBuilder:
    def __init__(self, connector_library: ConnectorLibrary | None = None) -> None:
        self.connector_library = connector_library or ConnectorLibrary()

    def build(self, cable_label: str, rows: list[WireConnectionRow]) -> tuple[CableAssembly, list[ValidationMessage]]:
        cable = CableAssembly(label=cable_label)
        messages: list[ValidationMessage] = []

        if cable_label.strip().upper() in INVALID_CABLE_LABELS:
            messages.append(ValidationMessage("error", "invalid-cable-label", f"Cable label is not usable: {cable_label!r}"))
            return cable, messages

        cable_specs = [row.cable_spec for row in rows if row.cable_spec]
        part_numbers = [row.cable_part_number for row in rows if row.cable_part_number]
        cable.cable_spec = most_common(cable_specs)
        cable.cable_part_number = most_common(part_numbers)

        endpoint_refs = {
            ref
            for row in rows
            for ref in [row.source_device_ref, row.endpoint_device_ref]
            if ref and not row.is_no_connection
        }
        if len(endpoint_refs) > 2:
            messages.append(
                ValidationMessage(
                    "warning",
                    "multi-endpoint-cable",
                    f"Cable label spans more than two device refs: {', '.join(sorted(endpoint_refs))}",
                )
            )

        seen_pin_pairs: Counter[tuple[str, str, str, str]] = Counter()
        conductor_index = 1
        for row in rows:
            if row.is_no_connection:
                cable.skipped_rows.append(row.source_row_num or -1)
                messages.append(ValidationMessage("warning", "no-connect-row", "Skipped no-connect row", row.source_row_num))
                continue
            if not row.source_device_ref or not row.endpoint_device_ref:
                messages.append(ValidationMessage("error", "missing-endpoint", "Missing source or destination device", row.source_row_num))
                continue
            if not row.source_terminal or not row.endpoint_terminal:
                messages.append(ValidationMessage("warning", "missing-terminal", "Missing source or destination terminal", row.source_row_num))
                continue
            if row.endpoint_device_ref.upper() == "FIELD":
                messages.append(ValidationMessage("warning", "field-endpoint", "Endpoint is FIELD and may need manual connector definition", row.source_row_num))

            pair = (row.source_device_ref, row.source_terminal, row.endpoint_device_ref, row.endpoint_terminal)
            seen_pin_pairs[pair] += 1
            if seen_pin_pairs[pair] > 1:
                messages.append(ValidationMessage("warning", "duplicate-pin-pair", "Duplicate source/destination pin pair", row.source_row_num))

            for ref in [row.source_device_ref, row.endpoint_device_ref]:
                if not self.connector_library.has(ref):
                    messages.append(ValidationMessage("warning", "unknown-connector", f"Connector not found in library: {ref}", row.source_row_num))

            cable.conductors.append(
                CableConductor(
                    index=conductor_index,
                    source_row_num=row.source_row_num,
                    source_ref=row.source_device_ref,
                    source_pin=row.source_terminal,
                    destination_ref=row.endpoint_device_ref,
                    destination_pin=row.endpoint_terminal,
                    color=normalize_wireviz_color(row.wire_color),
                    gauge_awg=row.awg,
                    signal=row.signal_type,
                    function=row.function_text,
                    wire_label=row.wire_label,
                )
            )
            conductor_index += 1

        if not cable.conductors:
            messages.append(ValidationMessage("error", "empty-cable", f"No drawable conductors found for {cable_label}"))

        return cable, messages


def most_common(values: list[str]) -> str | None:
    if not values:
        return None
    return Counter(values).most_common(1)[0][0]


WIREVIZ_COLOR_ALIASES = {
    "BLACK": "BK",
    "BLK": "BK",
    "BLUE": "BU",
    "BROWN": "BN",
    "GREEN": "GN",
    "GREY": "GY",
    "GRAY": "GY",
    "ORANGE": "OG",
    "PINK": "PK",
    "PURPLE": "VT",
    "RED": "RD",
    "VIOLET": "VT",
    "WHITE": "WH",
    "WHT": "WH",
    "YELLOW": "YE",
}


def normalize_wireviz_color(value: str | None) -> str | None:
    if not value:
        return None
    cleaned = value.strip().upper().replace("/", "-")
    return WIREVIZ_COLOR_ALIASES.get(cleaned, cleaned)
