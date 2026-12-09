"""Thin wrapper around the Databricks model serving endpoint."""

from ..config import settings
from ..tools.client import get_client


def query_model(messages):
    """Send the assembled message list to the configured chat model."""
    response = get_client().serving_endpoints.query(
        name=settings.MODEL_NAME, messages=messages
    )
    return response.choices[0].message.content
