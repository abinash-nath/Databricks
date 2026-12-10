"""A single shared WorkspaceClient (no Streamlit dependency)."""

from databricks.sdk import WorkspaceClient

_client = None


def get_client():
    """Module-level singleton Databricks SDK client."""
    global _client
    if _client is None:
        _client = WorkspaceClient()
    return _client
