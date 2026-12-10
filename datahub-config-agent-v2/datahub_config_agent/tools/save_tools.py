"""Save a validated pipeline config to its target directory."""

import io

from databricks.sdk.service.workspace import ImportFormat

from .client import get_client


def write_config(yaml_text, target_dir, pipeline_name):
    """Write a validated YAML config. Supports UC volume paths
    (/Volumes/...) and workspace folders (/Workspace/...).
    Returns the full target path.
    """
    target_path = f"{target_dir}/{pipeline_name}.yaml"

    if target_path.startswith("/Volumes/"):
        get_client().files.upload(
            file_path=target_path,
            contents=io.BytesIO(yaml_text.encode("utf-8")),
            overwrite=True,
        )
    else:
        get_client().workspace.upload(
            path=target_path,
            content=yaml_text.encode("utf-8"),
            format=ImportFormat.AUTO,
            overwrite=True,
        )
    return target_path
