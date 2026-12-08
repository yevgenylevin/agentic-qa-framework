from typing import Any

import yaml
from yaml.nodes import MappingNode


class ConfigurationError(Exception):
    """Raised when configuration content is invalid."""


class StrictSafeLoader(yaml.SafeLoader):

    def construct_mapping(
        self,
        node: MappingNode,
        deep: bool = False
    ) -> dict:

        mapping = {}

        for key_node, value_node in node.value:

            key = self.construct_object(
                key_node,
                deep=deep
            )

            if not isinstance(key, str):
                raise ConfigurationError(
                    f"Configuration keys must be strings: {key!r}"
                )

            if key in mapping:
                raise ConfigurationError(
                    f"Duplicate configuration key: {key!r} "
                    f"at line {key_node.start_mark.line + 1}"
                )

            value = self.construct_object(
                value_node,
                deep=deep
            )

            mapping[key] = value

        return mapping


def parse_configuration(content: str) -> dict[str, Any]:

    try:
        configuration = yaml.load(
            content,
            Loader=StrictSafeLoader
        )

    except yaml.YAMLError as error:
        raise ConfigurationError(
            f"Invalid YAML: {error}"
        ) from error

    if not isinstance(configuration, dict):
        raise ConfigurationError(
            "Configuration root must be a mapping, "
            f"got {type(configuration).__name__}"
        )

    if not configuration:
        raise ConfigurationError(
            "Configuration must not be empty"
        )

    return configuration