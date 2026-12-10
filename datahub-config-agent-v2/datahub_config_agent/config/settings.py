"""Runtime settings, driven by environment variables."""

import os

MODEL_NAME = os.environ.get(
    "CONFIG_AGENT_MODEL", "databricks-gpt-oss-120b"
)
CONFIG_TARGET_DIR = os.environ.get(
    "CONFIG_TARGET_DIR",
    "/Workspace/Users/rahulsorot89@gmail.com/datahub_ingestion/configs",
)
MAX_ATTEMPTS = 3

# Registration: the framework runner notebook that executes bronze
# ingestion, and the bare environment config filename it expects next to
# the pipeline configs (the notebook rejects full paths).
PIPELINE_RUNNER_NOTEBOOK = os.environ.get(
    "PIPELINE_RUNNER_NOTEBOOK",
    "/Users/rahulsorot89@gmail.com/datahub_ingestion/notebooks"
    "/run_bronze_pipeline",
)
ENVIRONMENT_CONFIG_FILE = os.environ.get(
    "ENVIRONMENT_CONFIG_FILE", "environment.yaml"
)
