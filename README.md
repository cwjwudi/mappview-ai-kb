# mappView AI Knowledge Base (Phase A)

Structured knowledge base and MCP server for **mapp View 6.4.0 widget properties**, extracted from the official B&R help documentation. Source HTML is read-only; all generated artifacts live in this project.

## Contents

| Path | Purpose |
|------|---------|
| `parser/parse_help.py` | ETL: HTML → JSON |
| `knowledge/` | Generated `widget-index.json`, `datatypes.json`, `enums.json` |
| `mcp-server/` | MCP server + CLI query tools |
| `skill/SKILL.md` | Cursor Agent Skill for widget lookup workflow |

## Stats (current build)

- **128** widgets
- **4493** property index entries
- Data types and enumerators from `widgets/definitions/`

## Setup

### 1. Install dependencies

```bash
pip install -r parser/requirements.txt
pip install -r mcp-server/requirements.txt
```

### 2. Regenerate knowledge base (optional)

Only needed after updating source help docs:

```bash
python parser/parse_help.py
# Or with explicit paths:
python parser/parse_help.py "D:/BRAutomation/.../mappview" "./knowledge"
```

### 3. Configure MCP in Cursor

Add to Cursor MCP settings (`~/.cursor/mcp.json` or project `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "mappview-widgets": {
      "command": "python",
      "args": [
        "D:/BRAutomation/AS63/AS6/Help-en/Data/visualization/mappview-ai-kb/mcp-server/server.py"
      ]
    }
  }
}
```

Adjust the path to match your machine. Restart Cursor after saving.

### 4. Install Cursor Skill (optional)

Copy or symlink the skill to your personal skills folder:

```
~/.cursor/skills/mappview-widgets/SKILL.md  ← copy from skill/SKILL.md
```

Or add as a project skill:

```
.cursor/skills/mappview-widgets/SKILL.md
```

## CLI Usage (without MCP)

```bash
# List all widgets
python mcp-server/cli.py list

# List chart widgets only
python mcp-server/cli.py list --category chart

# Get full Table widget reference
python mcp-server/cli.py get Table

# Search bindable properties related to "filter"
python mcp-server/cli.py search filter --bindable-only

# Look up a data type or enum
python mcp-server/cli.py datatype Boolean
python mcp-server/cli.py enum ImageAlign
```

## MCP Tools

| Tool | Description |
|------|-------------|
| `list_widgets` | List widgets, optional category filter |
| `get_widget` | Full widget: properties, styleable, actions, events |
| `search_properties` | Cross-widget property search |
| `get_datatype` | Data type definition |
| `get_enum` | Enumerator values |
| `list_categories` | All widget categories |

## Example Agent Workflow

User: *"Table 控件有哪些可绑定属性？"*

1. Agent calls `get_widget("Table")`
2. Filters properties where `bindable: true`
3. For unclear types, calls `get_datatype` / `get_enum`
4. Returns table with name, type, default, description

## Architecture

```
mappview/ (source HTML, read-only)
    ↓ parse_help.py
knowledge/*.json
    ↓ kb.py
mcp-server (MCP + CLI)  ←→  Cursor Agent + Skill
```

## Version

- Project release: **0.1.0** (see `VERSION` and `CHANGELOG.md`)
- Knowledge source: **mapp View 6.4.0** help

Project releases follow Semantic Versioning:

- Patch: fixes that do not change the MCP tool contract or knowledge schema.
- Minor: backward-compatible tools, fields, or knowledge-source upgrades.
- Major: incompatible MCP tool or knowledge-schema changes.

When releasing, update `VERSION` and `CHANGELOG.md` together, commit the release,
and create an annotated `vX.Y.Z` Git tag. Re-run the parser whenever Automation
Studio / mapp View help is upgraded.
