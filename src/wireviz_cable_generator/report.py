from __future__ import annotations

import json
from pathlib import Path

from .models import CableAssembly, ValidationMessage


def write_reports(cable: CableAssembly, messages: list[ValidationMessage], report_dir: str | Path) -> None:
    path = Path(report_dir)
    path.mkdir(parents=True, exist_ok=True)
    payload = {
        "cable": cable.label,
        "conductor_count": len(cable.conductors),
        "skipped_rows": cable.skipped_rows,
        "messages": [message.__dict__ for message in messages],
    }
    (path / f"{safe_name(cable.label)}.validation.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (path / f"{safe_name(cable.label)}.validation.md").write_text(markdown_report(cable, messages), encoding="utf-8")


def markdown_report(cable: CableAssembly, messages: list[ValidationMessage]) -> str:
    lines = [f"# {cable.label} Validation", "", f"Conductors: {len(cable.conductors)}", ""]
    if not messages:
        lines.append("No validation messages.")
        return "\n".join(lines) + "\n"
    lines.append("| Severity | Code | Row | Message |")
    lines.append("|---|---|---:|---|")
    for message in messages:
        row = "" if message.source_row_num is None else str(message.source_row_num)
        lines.append(f"| {message.severity} | {message.code} | {row} | {message.message} |")
    return "\n".join(lines) + "\n"


def safe_name(value: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in value)
