---
name: mappview-widgets
description: >-
  Query B&R mapp View 6.4 widget properties, styleable properties, actions,
  events, and data types. Use when the user asks about mappView widgets,
  widget properties, bindable properties, Automation Studio HMI controls,
  or which settings a mapp View control supports.
---

# mapp View Widget Reference (Phase A)

This skill guides lookup of **widget properties, actions, and events** from the official mapp View 6.4.0 help documentation. Do not guess property names or types — always query the knowledge base first.

## Prerequisites

The `mappview-widgets` MCP server must be configured in Cursor (see [README](../README.md)). If MCP is unavailable, run the CLI:

```bash
python mcp-server/cli.py get Button
python mcp-server/cli.py search "filter bindable" --bindable-only
```

## Workflow

1. **Identify the widget** — confirm exact widget name (e.g. `Table`, `Button`, `LineChart`).
2. **Call `get_widget(name)`** — retrieve properties, styleable properties, actions, events, capabilities.
3. **Resolve types** — if a property type is unclear, call `get_datatype` or `get_enum` using the `typeRef` field.
4. **Cross-widget search** — use `search_properties` when the user asks "which widgets have property X?" or "bindable datetime properties".
5. **Answer from retrieved data** — cite property name, type, bindable/necessary/default, and description.

## MCP Tools

| Tool | When to use |
|------|-------------|
| `list_widgets` | Browse widgets; filter by category (`buttons`, `chart`, `data`, `text`, `container`, …) |
| `get_widget` | Full reference for one widget |
| `search_properties` | Find properties across widgets by keyword |
| `get_datatype` | Boolean, String, StyleReference, AutoSize, etc. |
| `get_enum` | ImageAlign, AlarmListType, etc. |
| `list_categories` | List all widget categories |
| `get_version` | Project, knowledge, and mapp View source versions |

## Widget Categories

`buttons`, `chart`, `container`, `data`, `datetime`, `drawing`, `image`, `login`, `media`, `motion`, `numeric`, `process`, `selector`, `system`, `text`

## Answer Format

When listing properties, use a table or structured list:

| Property | Type | Bindable | Default | Description |
|----------|------|----------|---------|-------------|

For actions/events, include argument names and types.

Always mention:
- **Widget class** (A/B/C) and **licensing** when relevant to performance or licensing questions
- Whether a property is **bindable** (can link to OPC UA / PLC variable)
- **Child widgets** when the user asks about composite widgets (e.g. Table needs TableItem; LineChart has LineChartGraph, axes, etc.)

## Rules

- **Never invent** property names, types, defaults, or events not returned by the knowledge base.
- Property names are **camelCase** (e.g. `enable`, `visible`, `permissionOperate`).
- Common inherited properties on most widgets: `enable`, `visible`, `style`, `permissionOperate`, `permissionView`.
- `enable` and `visible` are inherited from container widgets to children.
- If widget not found, call `list_widgets` and suggest closest match.
- This skill covers **widget reference only** (Phase A). Engineering workflows (pages, layouts, event configuration) are out of scope unless the user explicitly expands scope.

## Composite Widgets (quick reference)

| Parent | Typical children |
|--------|------------------|
| Table | TableItem, TableItemDateTime, TableItemImageList |
| AlarmList | AlarmListItem |
| LineChart | LineChartGraph, LineChartTimeAxis, LineChartYAxis, cursors |
| TabControl | TabItem |
| FlexBox | FlexBoxItem |
| Sequencer | SequencerStepItem, SequencerTable, … |

For child widget properties, call `get_widget` on each child name separately.

## Rebuild Knowledge Base

When B&R updates help documentation:

```bash
pip install -r parser/requirements.txt
python parser/parse_help.py
```

Source docs path defaults to sibling `mappview/` folder. Output goes to `knowledge/`.
