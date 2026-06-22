"""Shared knowledge-base access for MCP server and CLI."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"


class KnowledgeBase:
    def __init__(self, knowledge_dir: Path | None = None) -> None:
        base = knowledge_dir or KNOWLEDGE_DIR
        with open(base / "widget-index.json", encoding="utf-8") as f:
            widget_data = json.load(f)
        with open(base / "datatypes.json", encoding="utf-8") as f:
            self.datatypes: dict[str, dict] = json.load(f)
        with open(base / "enums.json", encoding="utf-8") as f:
            self.enums: dict[str, dict] = json.load(f)

        self.version = widget_data.get("version", "")
        self.widgets: dict[str, dict] = widget_data.get("widgets", {})
        self.property_index: list[dict] = widget_data.get("propertyIndex", [])
        self._name_map = {name.lower(): name for name in self.widgets}
        self._categories = sorted({w["category"] for w in self.widgets.values() if w.get("category")})

    def resolve_widget_name(self, name: str) -> str | None:
        if name in self.widgets:
            return name
        lower = name.lower()
        if lower in self._name_map:
            return self._name_map[lower]
        compact = re.sub(r"[\s_-]+", "", lower)
        for key in self.widgets:
            if re.sub(r"[\s_-]+", "", key.lower()) == compact:
                return key
        return None

    def list_widgets(self, category: str | None = None) -> list[dict[str, Any]]:
        items = []
        for name, widget in sorted(self.widgets.items()):
            if category and widget.get("category", "").lower() != category.lower():
                continue
            cap = widget.get("capabilities", {})
            items.append(
                {
                    "name": name,
                    "category": widget.get("category", ""),
                    "summary": widget.get("summary", ""),
                    "widgetClass": cap.get("widgetClass", ""),
                    "licensing": cap.get("licensing", ""),
                    "propertyCount": len(widget.get("properties", [])),
                    "styleableCount": len(widget.get("styleableProperties", [])),
                    "actionCount": len(widget.get("actions", [])),
                    "eventCount": len(widget.get("events", [])),
                }
            )
        return items

    def get_widget(self, name: str, include_types: bool = False) -> dict[str, Any] | None:
        resolved = self.resolve_widget_name(name)
        if not resolved:
            return None
        widget = json.loads(json.dumps(self.widgets[resolved]))
        if include_types:
            widget["resolvedTypes"] = self._resolve_widget_types(widget)
        return widget

    def _resolve_widget_types(self, widget: dict) -> dict[str, dict]:
        resolved: dict[str, dict] = {}
        for section in ("properties", "styleableProperties"):
            for prop in widget.get(section, []):
                ref = prop.get("typeRef", "")
                if ref and ref not in resolved:
                    if ref.startswith("Datatype"):
                        resolved[ref] = self.datatypes.get(ref, {})
                    elif ref.startswith("Enum"):
                        resolved[ref] = self.enums.get(ref, {})
        return resolved

    def get_datatype(self, name: str) -> dict | None:
        key = name if name.startswith("Datatype") else f"Datatype{name}"
        return self.datatypes.get(key)

    def get_enum(self, name: str) -> dict | None:
        key = name if name.startswith("Enum") else f"Enum{name}"
        return self.enums.get(key)

    def search_properties(
        self,
        query: str,
        *,
        bindable_only: bool = False,
        category: str | None = None,
        limit: int = 30,
    ) -> list[dict]:
        q = query.lower().strip()
        if not q:
            return []
        results: list[dict] = []
        for entry in self.property_index:
            if bindable_only and not entry.get("bindable"):
                continue
            if category and entry.get("category", "").lower() != category.lower():
                continue
            haystack = " ".join(
                [
                    entry.get("widget", ""),
                    entry.get("property", ""),
                    entry.get("type", ""),
                    entry.get("description", ""),
                ]
            ).lower()
            if q in haystack:
                results.append(entry)
                if len(results) >= limit:
                    break
        return results

    def list_categories(self) -> list[str]:
        return self._categories
