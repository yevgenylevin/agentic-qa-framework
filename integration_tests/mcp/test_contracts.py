"""Projection boundary tests run explicitly with the MCP suite."""

import json

import pytest

from exercises.agentic_qa.mcp_contracts import ProjectionLimitError, bounded_json


def test_bounded_projection_accepts_valid_json() -> None:
    data = {"source": "fixture", "items": ["x" * 256] * 50}
    assert json.loads(bounded_json(data)) == data


@pytest.mark.parametrize(
    "data",
    [
        {"summary": "x" * 257},
        {"items": ["x"] * 51},
        {"items": ["é" * 256] * 33},
        {str(index): "x" for index in range(51)},
    ],
)
def test_bounded_projection_rejects_oversized_data(data) -> None:
    with pytest.raises(ProjectionLimitError, match="^PROJECTION_LIMIT$"):
        bounded_json(data)
