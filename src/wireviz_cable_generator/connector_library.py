from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .models import ConnectorDefinition


class ConnectorLibrary:
    def __init__(self, connectors: dict[str, ConnectorDefinition] | None = None) -> None:
        self.connectors = connectors or {}

    @classmethod
    def load(cls, path: str | Path | None) -> "ConnectorLibrary":
        if path is None:
            return cls()
        library_path = Path(path)
        if not library_path.exists():
            raise FileNotFoundError(f"Connector library not found: {library_path}")
        data = yaml.safe_load(library_path.read_text(encoding="utf-8")) or {}
        connectors: dict[str, ConnectorDefinition] = {}
        for ref, raw in (data.get("connectors") or {}).items():
            item = raw or {}
            image = item.get("image")
            image_path = (library_path.parent / image).resolve() if image else None
            pinlabels = normalize_pinlabels(item.get("pinlabels") or {})
            connectors[str(ref)] = ConnectorDefinition(
                ref=str(ref),
                connector_type=item.get("type"),
                subtype=item.get("subtype"),
                manufacturer=item.get("manufacturer"),
                part_number=item.get("part_number"),
                image=image_path,
                pinlabels=pinlabels,
            )
        return cls(connectors)

    def get(self, ref: str) -> ConnectorDefinition | None:
        return self.connectors.get(ref)

    def has(self, ref: str) -> bool:
        return ref in self.connectors


def normalize_pinlabels(value: Any) -> dict[str, str]:
    if isinstance(value, dict):
        return {str(k): str(v) for k, v in value.items()}
    if isinstance(value, list):
        return {str(index): str(label) for index, label in enumerate(value, start=1)}
    return {}
