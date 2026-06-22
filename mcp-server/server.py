#!/usr/bin/env python3
"""mapp View widget knowledge-base MCP server."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(PROJECT_ROOT))

from kb import KnowledgeBase
from project_version import MAPPVIEW_SOURCE_VERSION, PROJECT_VERSION

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    print(
        "Missing dependency: pip install mcp",
        file=sys.stderr,
    )
    raise

mcp = FastMCP("mappview-widgets")
kb = KnowledgeBase()


@mcp.tool()
def list_widgets(category: str = "") -> str:
    """List mapp View widgets. Optionally filter by category (buttons, chart, data, text, etc.)."""
    items = kb.list_widgets(category=category or None)
    return json.dumps(
        {
            "version": kb.version,
            "count": len(items),
            "categories": kb.list_categories(),
            "widgets": items,
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def get_widget(name: str, include_types: bool = True) -> str:
    """Get full widget reference: properties, styleable properties, actions, events, capabilities."""
    widget = kb.get_widget(name, include_types=include_types)
    if not widget:
        return json.dumps(
            {"error": f"Widget not found: {name}", "hint": "Use list_widgets to browse available widgets."},
            ensure_ascii=False,
            indent=2,
        )
    return json.dumps(widget, ensure_ascii=False, indent=2)


@mcp.tool()
def search_properties(
    query: str,
    bindable_only: bool = False,
    category: str = "",
    limit: int = 30,
) -> str:
    """Search widget properties across all widgets by name, type, or description."""
    results = kb.search_properties(
        query,
        bindable_only=bindable_only,
        category=category or None,
        limit=limit,
    )
    return json.dumps(
        {"query": query, "count": len(results), "results": results},
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def get_datatype(name: str) -> str:
    """Get mapp View data type definition (e.g. Boolean, String, StyleReference)."""
    item = kb.get_datatype(name)
    if not item:
        return json.dumps({"error": f"Data type not found: {name}"}, ensure_ascii=False, indent=2)
    return json.dumps(item, ensure_ascii=False, indent=2)


@mcp.tool()
def get_enum(name: str) -> str:
    """Get mapp View enumerator definition and allowed values (e.g. ImageAlign, AlarmListType)."""
    item = kb.get_enum(name)
    if not item:
        return json.dumps({"error": f"Enumerator not found: {name}"}, ensure_ascii=False, indent=2)
    return json.dumps(item, ensure_ascii=False, indent=2)


@mcp.tool()
def list_categories() -> str:
    """List all widget categories in the knowledge base."""
    return json.dumps({"categories": kb.list_categories()}, ensure_ascii=False, indent=2)


@mcp.tool()
def get_version() -> str:
    """Get the project release and mapp View documentation source versions."""
    return json.dumps(
        {
            "projectVersion": PROJECT_VERSION,
            "mappViewSourceVersion": MAPPVIEW_SOURCE_VERSION,
            "knowledgeVersion": kb.version,
        },
        ensure_ascii=False,
        indent=2,
    )


if __name__ == "__main__":
    mcp.run()
