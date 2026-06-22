"""Single source of truth for project and knowledge-source versions."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
PROJECT_VERSION = (PROJECT_ROOT / "VERSION").read_text(encoding="utf-8").strip()
MAPPVIEW_SOURCE_VERSION = "6.4.0"
