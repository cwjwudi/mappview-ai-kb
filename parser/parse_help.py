#!/usr/bin/env python3
"""Parse mapp View help HTML into structured JSON knowledge base."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from bs4 import BeautifulSoup, NavigableString, Tag
from project_version import MAPPVIEW_SOURCE_VERSION

DEFAULT_SOURCE = Path(__file__).resolve().parent.parent.parent / "mappview"
DEFAULT_OUTPUT = Path(__file__).resolve().parent.parent / "knowledge"


def text_of(element: Tag | None) -> str:
    if element is None:
        return ""
    return re.sub(r"\s+", " ", element.get_text(" ", strip=True)).strip()


def has_check_icon(cell: Tag | None) -> bool:
    if cell is None:
        return False
    for img in cell.find_all("img"):
        src = (img.get("src") or "").lower()
        if "check" in src:
            return True
    return False


def extract_type_info(cell: Tag | None) -> tuple[str, str | None]:
    if cell is None:
        return "", None
    link = cell.find("a", class_="link-anchor")
    if link:
        href = link.get("href") or ""
        anchor = href.split("#")[-1] if "#" in href else None
        return text_of(link), anchor
    return text_of(cell), None


def extract_arguments(cell: Tag | None) -> list[dict[str, str]]:
    if cell is None:
        return []
    args: list[dict[str, str]] = []
    for li in cell.find_all("li", class_="enum-element"):
        raw = text_of(li)
        if not raw:
            continue
        name_match = re.match(r"^([\w]+)\s*:", raw)
        arg_name = name_match.group(1) if name_match else raw.split(":")[0].strip()
        type_ref = None
        type_name = ""
        link = li.find("a", class_="link-anchor")
        if link:
            type_name = text_of(link)
            href = link.get("href") or ""
            if "#" in href:
                type_ref = href.split("#")[-1]
        desc = raw
        if ":" in raw:
            desc = raw.split(":", 1)[1].strip()
            if type_name:
                desc = desc.replace(type_name, "", 1).strip()
        args.append(
            {
                "name": arg_name,
                "type": type_name,
                "typeRef": type_ref or "",
                "description": desc,
            }
        )
    return args


def parse_property_table(table: Tag, full_columns: bool) -> list[dict]:
    rows = table.find_all("tr", class_="table-row")
    if not rows:
        return []
    header_cells = [text_of(th).lower() for th in rows[0].find_all("th")]
    if not header_cells or header_cells[0] != "name":
        return []

    properties: list[dict] = []
    for row in rows[1:]:
        cells = row.find_all("td")
        if not cells:
            continue
        name = text_of(cells[0])
        if not name:
            continue

        type_name, type_ref = extract_type_info(cells[1] if len(cells) > 1 else None)
        description = text_of(cells[2]) if len(cells) > 2 else ""

        if full_columns:
            bindable = has_check_icon(cells[3]) if len(cells) > 3 else False
            necessary = has_check_icon(cells[4]) if len(cells) > 4 else False
            default = text_of(cells[5]) if len(cells) > 5 else ""
            properties.append(
                {
                    "name": name,
                    "type": type_name,
                    "typeRef": type_ref or "",
                    "description": description,
                    "bindable": bindable,
                    "necessary": necessary,
                    "default": default,
                }
            )
        else:
            default = text_of(cells[3]) if len(cells) > 3 else ""
            properties.append(
                {
                    "name": name,
                    "type": type_name,
                    "typeRef": type_ref or "",
                    "description": description,
                    "default": default,
                }
            )
    return properties


def parse_actions_events_table(table: Tag) -> list[dict]:
    rows = table.find_all("tr", class_="table-row")
    if not rows:
        return []
    header = [text_of(th).lower() for th in rows[0].find_all("th")]
    if not header or header[0] != "name":
        return []

    items: list[dict] = []
    for row in rows[1:]:
        cells = row.find_all("td")
        if not cells:
            continue
        name = text_of(cells[0])
        if not name:
            continue
        description = text_of(cells[1]) if len(cells) > 1 else ""
        arguments = extract_arguments(cells[2]) if len(cells) > 2 else []
        items.append(
            {
                "name": name,
                "description": description,
                "arguments": arguments,
            }
        )
    return items


def parse_dropdown_section(soup: BeautifulSoup, title: str) -> list[dict] | None:
    for dropdown in soup.find_all("div", class_="dropdown-ct"):
        title_el = dropdown.find("span", class_="dropdown-title-text")
        if title_el and text_of(title_el) == title:
            table = dropdown.find("table", class_="parameter_tab")
            if not table:
                return []
            full_columns = title == "Properties"
            return parse_property_table(table, full_columns=full_columns)
    return None


def parse_actions_events(soup: BeautifulSoup) -> tuple[list[dict], list[dict]]:
    actions: list[dict] = []
    events: list[dict] = []
    for dropdown in soup.find_all("div", class_="dropdown-ct"):
        title_el = dropdown.find("span", class_="dropdown-title-text")
        title = text_of(title_el)
        table = dropdown.find("table", class_="parameter_tab")
        if not table:
            continue
        if title == "Actions":
            actions = parse_actions_events_table(table)
        elif title == "Events":
            events = parse_actions_events_table(table)
    return actions, events


def parse_capability_matrix(soup: BeautifulSoup) -> dict:
    for table in soup.find_all("table", class_="parameter_tab"):
        headers = [text_of(th) for th in table.find_all("th")]
        header_text = " ".join(headers).lower()
        if "widget class" not in header_text:
            continue
        data_row = table.find("tr", class_="table-row")
        if not data_row:
            continue
        rows = table.find_all("tr", class_="table-row")
        if len(rows) < 2:
            continue
        cells = rows[1].find_all("td")
        if len(cells) < 5:
            continue

        def yes_no(cell: Tag) -> bool:
            return has_check_icon(cell) or "yes" in text_of(cell).lower()

        return {
            "widgetClass": text_of(cells[0]),
            "compoundWidget": yes_no(cells[1]),
            "keyboardSupport": yes_no(cells[2]),
            "percentSizeSupport": yes_no(cells[3]),
            "licensing": text_of(cells[4]),
        }
    return {}


def parse_widget_html(path: Path, source_root: Path) -> dict | None:
    html = path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(html, "lxml")

    if not soup.find("span", string=lambda s: s and s.strip() == "Properties"):
        return None

    name_el = soup.find("h1", class_="headline-content")
    widget_name = text_of(name_el)
    if not widget_name:
        return None

    summary = ""
    first_desc = soup.find("div", class_="blockRule")
    if first_desc:
        par = first_desc.find("p", class_="par0")
        summary = text_of(par)

    rel_parts = path.relative_to(source_root / "widgets").parts
    category = rel_parts[0] if rel_parts else ""

    capabilities = parse_capability_matrix(soup)
    properties = parse_dropdown_section(soup, "Properties") or []
    styleable = parse_dropdown_section(soup, "Styleable properties") or []

    actions_path = path.parent / "aktionen_und_ereignisse.html"
    actions: list[dict] = []
    events: list[dict] = []
    if actions_path.exists():
        ae_soup = BeautifulSoup(actions_path.read_text(encoding="utf-8", errors="replace"), "lxml")
        actions, events = parse_actions_events(ae_soup)

    return {
        "name": widget_name,
        "category": category,
        "sourcePath": str(path.relative_to(source_root)).replace("\\", "/"),
        "actionsEventsPath": (
            str(actions_path.relative_to(source_root)).replace("\\", "/")
            if actions_path.exists()
            else ""
        ),
        "summary": summary,
        "capabilities": capabilities,
        "properties": properties,
        "styleableProperties": styleable,
        "actions": actions,
        "events": events,
    }


def parse_name_and_anchor(cell: Tag) -> tuple[str, str | None]:
    anchor = cell.find("a", attrs={"name": True})
    anchor_name = anchor.get("name") if anchor else None
    name_text = text_of(cell)
    if anchor_name and anchor_name.startswith("Datatype"):
        return name_text.replace(anchor_name, "").strip(), anchor_name
    if anchor_name and anchor_name.startswith("Enum"):
        return name_text.replace(anchor_name, "").strip(), anchor_name
    return name_text, anchor_name


def parse_enum_values(cell: Tag) -> list[str]:
    values: list[str] = []
    for li in cell.find_all("li", class_="enum-element"):
        value = text_of(li)
        if value:
            values.append(value)
    return values


def parse_datatypes(path: Path) -> dict[str, dict]:
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="replace"), "lxml")
    table = soup.find("table", class_="parameter_tab")
    if not table:
        return {}

    result: dict[str, dict] = {}
    for row in table.find_all("tr", class_="table-row")[1:]:
        cells = row.find_all("td")
        if len(cells) < 2:
            continue
        name, anchor = parse_name_and_anchor(cells[0])
        if not name:
            continue
        key = anchor or f"Datatype{name}"
        if not key.startswith("Datatype"):
            key = f"Datatype{name}"
        result[key] = {
            "name": name,
            "id": key,
            "description": text_of(cells[1]),
            "examples": parse_enum_values(cells[1]),
        }
    return result


def parse_enums(path: Path) -> dict[str, dict]:
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="replace"), "lxml")
    table = soup.find("table", class_="parameter_tab")
    if not table:
        return {}

    result: dict[str, dict] = {}
    for row in table.find_all("tr", class_="table-row")[1:]:
        cells = row.find_all("td")
        if len(cells) < 2:
            continue
        name, anchor = parse_name_and_anchor(cells[0])
        if not name:
            continue
        key = anchor or f"Enum{name}"
        if not key.startswith("Enum"):
            key = f"Enum{name}"
        result[key] = {
            "name": name,
            "id": key,
            "description": text_of(cells[1]),
            "values": parse_enum_values(cells[1]),
        }
    return result


def build_property_index(widgets: dict[str, dict]) -> list[dict]:
    index: list[dict] = []
    for widget in widgets.values():
        for prop in widget.get("properties", []):
            index.append(
                {
                    "widget": widget["name"],
                    "category": widget["category"],
                    "property": prop["name"],
                    "type": prop["type"],
                    "bindable": prop.get("bindable", False),
                    "description": prop.get("description", ""),
                }
            )
        for prop in widget.get("styleableProperties", []):
            index.append(
                {
                    "widget": widget["name"],
                    "category": widget["category"],
                    "property": prop["name"],
                    "type": prop["type"],
                    "bindable": False,
                    "styleable": True,
                    "description": prop.get("description", ""),
                }
            )
    return index


def main() -> int:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUTPUT
    output.mkdir(parents=True, exist_ok=True)

    widgets_dir = source / "widgets"
    widget_files = sorted(widgets_dir.rglob("*.html"))
    widgets_by_name: dict[str, dict] = {}

    for path in widget_files:
        if path.name == "aktionen_und_ereignisse.html":
            continue
        parsed = parse_widget_html(path, source)
        if not parsed:
            continue
        key = parsed["name"]
        if key in widgets_by_name:
            existing = widgets_by_name[key]
            if len(parsed["properties"]) > len(existing.get("properties", [])):
                widgets_by_name[key] = parsed
        else:
            widgets_by_name[key] = parsed

    datatypes_path = widgets_dir / "definitions" / "datatypes.html"
    enums_path = widgets_dir / "definitions" / "enum.html"

    knowledge = {
        "version": MAPPVIEW_SOURCE_VERSION,
        "source": {
            "product": "B&R mapp View",
            "documentationVersion": MAPPVIEW_SOURCE_VERSION,
            "pathHint": "Help-en/Data/visualization/mappview",
        },
        "widgetCount": len(widgets_by_name),
        "widgets": widgets_by_name,
        "propertyIndex": build_property_index(widgets_by_name),
    }

    (output / "widget-index.json").write_text(
        json.dumps(knowledge, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output / "datatypes.json").write_text(
        json.dumps(parse_datatypes(datatypes_path), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output / "enums.json").write_text(
        json.dumps(parse_enums(enums_path), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Parsed {len(widgets_by_name)} widgets -> {output / 'widget-index.json'}")
    print(f"Property index entries: {len(knowledge['propertyIndex'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
