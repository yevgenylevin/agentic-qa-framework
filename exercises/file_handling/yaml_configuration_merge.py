from copy import deepcopy
from typing import Any


def merge_configurations(
    base: dict[str, Any],
    override: dict[str, Any]
) -> dict[str, Any]:

    merged = deepcopy(base)

    for key, value in override.items():

        if (
            key in merged
            and isinstance(merged[key], dict)
            and isinstance(value, dict)
        ):
            merged[key] = merge_configurations(
                merged[key],
                value
            )

        else:
            merged[key] = deepcopy(value)

    return merged