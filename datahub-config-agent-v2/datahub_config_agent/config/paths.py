"""Filesystem locations for the package assets."""

from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PACKAGE_ROOT / "assets"

GENERATION_PROMPT_PATH = ASSETS_DIR / "generation_prompt.md"
ENVIRONMENT_YAML_PATH = ASSETS_DIR / "environment.yaml"
