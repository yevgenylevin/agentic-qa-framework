
from pathlib import Path
from shutil import copytree

import pytest
import yaml

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
)

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)

from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
)


CONFIG_DIRECTORY = (
    Path(__file__).resolve().parents[1]
    / "exercises"
    / "file_handling"
    / "config"
)


@pytest.fixture
def isolated_configuration(tmp_path):

    config_directory = tmp_path / "config"

    copytree(
        CONFIG_DIRECTORY,
        config_directory,
    )

    return {
        "base_path": config_directory / "qa_config.yaml",
        "environment_path": (
            config_directory
            / "environments"
            / "staging.yaml"
        ),
        "env_path": tmp_path / ".env",
    }


def read_yaml(path):

    return yaml.safe_load(
        path.read_text(encoding="utf-8")
    )


def write_yaml(path, configuration):

    path.write_text(
        yaml.safe_dump(
            configuration,
            sort_keys=False,
        ),
        encoding="utf-8",
    )


@pytest.mark.parametrize(
    "source",
    [
        "base_yaml",
        "environment_yaml",
        "dotenv",
        "process",
        "runtime",
    ],
)
@pytest.mark.parametrize(
    "section,field,variable,internal_value,external_value,valid",
    [
        pytest.param(
            "browser", "timeout",
            "QA_TIMEOUT",
            300000, "300", True,
            id="maximum-timeout",
        ),
        pytest.param(
            "browser", "timeout",
            "QA_TIMEOUT",
            301000, "301", False,
            id="above-maximum-timeout",
        ),
        pytest.param(
            "execution", "retries",
            "QA_RETRIES",
            5, "5", True,
            id="maximum-retries",
        ),
        pytest.param(
            "execution", "retries",
            "QA_RETRIES",
            6, "6", False,
            id="above-maximum-retries",
        ),
    ],
)
def test_configuration_source_consistency(
    isolated_configuration,
    source,
    section,
    field,
    variable,
    internal_value,
    external_value,
    valid,
):

    base_path = isolated_configuration["base_path"]

    environment_path = (
        isolated_configuration["environment_path"]
    )

    env_path = isolated_configuration["env_path"]

    process_environment = {}
    runtime_overrides = None

    if source == "base_yaml":

        configuration = read_yaml(base_path)

        configuration[section][field] = internal_value

        write_yaml(base_path, configuration)

        # Prevent the environment layer from replacing
        # the value inherited from the base configuration.

        environment_config = read_yaml(environment_path)

        environment_config.get(section, {}).pop(
            field,
            None,
        )

        write_yaml(
            environment_path,
            environment_config,
        )

    elif source == "environment_yaml":

        configuration = read_yaml(environment_path)

        configuration.setdefault(section, {})[field] = (
            internal_value
        )

        write_yaml(
            environment_path,
            configuration,
        )

    elif source == "dotenv":

        env_path.write_text(
            f"{variable}={external_value}\n",
            encoding="utf-8",
        )

    elif source == "process":

        process_environment[variable] = external_value

    elif source == "runtime":

        runtime_overrides = {
            section: {
                field: internal_value,
            }
        }

    arguments = {
        "base_path": base_path,
        "env_path": env_path,
        "process_environment": process_environment,
        "runtime_overrides": runtime_overrides,
    }

    if valid:

        configuration = load_unified_configuration(
            "staging",
            **arguments,
        )

        actual = configuration[section][field]

        assert type(actual) is int
        assert actual == internal_value

    else:

        if source in {"dotenv", "process"}:

            expected_exception = EnvironmentVariableError
            expected_identifier = variable

        else:

            expected_exception = ConfigurationError
            expected_identifier = f"{section}.{field}"

        with pytest.raises(expected_exception) as error:

            load_unified_configuration(
                "staging",
                **arguments,
            )

        assert expected_identifier in str(error.value)
