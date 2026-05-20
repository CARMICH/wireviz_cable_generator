from __future__ import annotations

import sqlite3
from pathlib import Path

from .models import WireConnectionRow

WIRE_CONNECTION_COLUMNS = [
    "connection_id",
    "source_row_num",
    "source_device_ref",
    "source_terminal",
    "function_text",
    "signal_type",
    "cable_label",
    "cable_spec",
    "cable_part_number",
    "wire_label",
    "conductor_description",
    "wire_part_number",
    "wire_color",
    "awg",
    "endpoint_text",
    "endpoint_device_ref",
    "endpoint_terminal",
    "is_field_connection",
    "is_no_connection",
    "review_status",
]


class WireExplorerDatabase:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found: {self.db_path}")
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def list_cables(self, include_blank: bool = False) -> list[tuple[str, int]]:
        where = ""
        if not include_blank:
            where = "WHERE cable_label IS NOT NULL AND TRIM(cable_label) <> '' AND TRIM(cable_label) <> '?'"
        with self.connect() as conn:
            rows = conn.execute(
                f"""
                SELECT COALESCE(NULLIF(TRIM(cable_label), ''), '(blank)') AS cable_label,
                       COUNT(*) AS row_count
                FROM wire_connections
                {where}
                GROUP BY COALESCE(NULLIF(TRIM(cable_label), ''), '(blank)')
                ORDER BY cable_label
                """
            ).fetchall()
        return [(str(row["cable_label"]), int(row["row_count"])) for row in rows]

    def load_cable_rows(self, cable_label: str) -> list[WireConnectionRow]:
        cols = ", ".join(WIRE_CONNECTION_COLUMNS)
        with self.connect() as conn:
            rows = conn.execute(
                f"""
                SELECT {cols}
                FROM wire_connections
                WHERE TRIM(cable_label) = ?
                ORDER BY source_row_num, connection_id
                """,
                (cable_label.strip(),),
            ).fetchall()
        return [WireConnectionRow.from_sqlite_row(row) for row in rows]

    def load_all_labeled_rows(self) -> dict[str, list[WireConnectionRow]]:
        result: dict[str, list[WireConnectionRow]] = {}
        for cable_label, _ in self.list_cables(include_blank=False):
            result[cable_label] = self.load_cable_rows(cable_label)
        return result
