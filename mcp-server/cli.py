#!/usr/bin/env python3
"""CLI for testing the mapp View knowledge base without MCP."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(PROJECT_ROOT))

from kb import KnowledgeBase
from project_version import MAPPVIEW_SOURCE_VERSION, PROJECT_VERSION


def main() -> int:
    parser = argparse.ArgumentParser(description="Query mapp View widget knowledge base")
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {PROJECT_VERSION} (mapp View {MAPPVIEW_SOURCE_VERSION})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    list_p = sub.add_parser("list", help="List widgets")
    list_p.add_argument("--category", default="")

    get_p = sub.add_parser("get", help="Get widget details")
    get_p.add_argument("name")

    search_p = sub.add_parser("search", help="Search properties")
    search_p.add_argument("query")
    search_p.add_argument("--bindable-only", action="store_true")
    search_p.add_argument("--category", default="")
    search_p.add_argument("--limit", type=int, default=20)

    type_p = sub.add_parser("datatype", help="Get data type")
    type_p.add_argument("name")

    enum_p = sub.add_parser("enum", help="Get enumerator")
    enum_p.add_argument("name")

    args = parser.parse_args()
    kb = KnowledgeBase()

    if args.command == "list":
        data = kb.list_widgets(category=args.category or None)
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.command == "get":
        data = kb.get_widget(args.name, include_types=True)
        if not data:
            print(f"Widget not found: {args.name}", file=sys.stderr)
            return 1
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.command == "search":
        data = kb.search_properties(
            args.query,
            bindable_only=args.bindable_only,
            category=args.category or None,
            limit=args.limit,
        )
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.command == "datatype":
        data = kb.get_datatype(args.name)
        if not data:
            print(f"Data type not found: {args.name}", file=sys.stderr)
            return 1
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.command == "enum":
        data = kb.get_enum(args.name)
        if not data:
            print(f"Enumerator not found: {args.name}", file=sys.stderr)
            return 1
        print(json.dumps(data, ensure_ascii=False, indent=2))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
