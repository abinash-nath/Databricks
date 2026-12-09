"""Cached loaders for the static assets shipped with the package."""

from functools import lru_cache

import yaml

from .paths import ENVIRONMENT_YAML_PATH, GENERATION_PROMPT_PATH


@lru_cache(maxsize=1)
def load_system_prompt():
    """The LLM system prompt (generation_prompt.md)."""
    return GENERATION_PROMPT_PATH.read_text(encoding="utf-8")


@lru_cache(maxsize=1)
def load_environment_config():
    """The framework environment configuration (environment.yaml)."""
    with open(ENVIRONMENT_YAML_PATH, "r") as f:
        return yaml.safe_load(f)