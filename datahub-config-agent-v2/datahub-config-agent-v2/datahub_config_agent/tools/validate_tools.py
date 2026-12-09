"""Validation against the embedded framework validator.

The ONLY call site for the validator copy: keeps a single import path so
the contract stays auditable.
"""

import yaml

from ..assets.config_validator import validate_config
from ..config.assets import load_environment_config


def validate_pipeline_config(yaml_text, environment_config=None):
    """Parse a pipeline YAML string and validate it against the embedded
    framework validator. Returns the parsed config; raises on any error.
    """
    if environment_config is None:
        environment_config = load_environment_config()
    pipeline_config = yaml.safe_load(yaml_text)
    validate_config(environment_config, pipeline_config)
    return pipeline_config
