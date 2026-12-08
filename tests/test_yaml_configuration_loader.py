from copy import deepcopy
from pathlib import Path
from shutil import copytree

import pytest
import yaml

from exercises.file_handling.yaml_configuration_loader import (
    BASE_CONFIG_PATH,
    load_configuration
)

from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError
)


@pytest.fixture
def temporary_config(tmp_path):

    config_directory = tmp_path / "config"

    copytree(
        BASE_CONFIG_PATH.parent,
        config_directory
    )

    return config_directory / "qa_config.yaml"

@pytest.mark.parametrize(
    "environment,timeout,headless,retries",
    [
        ("development", 60000, False, 0),
        ("staging", 30000, True, 2),
        ("production", 15000, True, 0)
    ]
)
def test_load_environment(
    temporary_config,
    environment,
    timeout,
    headless,
    retries
):

    configuration = load_configuration(
        environment,
        base_path=temporary_config
    )

    assert configuration["environment"] == environment
    assert configuration["browser"]["name"] == "chromium"
    assert configuration["browser"]["timeout"] == timeout
    assert configuration["browser"]["headless"] is headless
    assert configuration["execution"]["retries"] == retries

def test_runtime_override_precedence(temporary_config):

    overrides = {
        "browser": {
            "name": "firefox",
            "timeout": 10000
        },
        "execution": {
            "retries": 5
        }
    }

    original_overrides = deepcopy(overrides)

    configuration = load_configuration(
        "development",
        runtime_overrides=overrides,
        base_path=temporary_config
    )

    assert configuration["browser"]["name"] == "firefox"
    assert configuration["browser"]["timeout"] == 10000
    assert configuration["browser"]["headless"] is False
    assert configuration["execution"]["retries"] == 5

    assert overrides == original_overrides

def test_configuration_loading_isolation(temporary_config):

    original_files = {
        path: path.read_bytes()
        for path in temporary_config.parent.rglob("*.yaml")
    }

    first = load_configuration(
        "development",
        base_path=temporary_config
    )

    first["browser"]["name"] = "firefox"
    first["browser"]["timeout"] = 1
    first["reporting"]["formats"].append("xml")

    second = load_configuration(
        "development",
        base_path=temporary_config
    )

    assert second["browser"]["name"] == "chromium"
    assert second["browser"]["timeout"] == 60000
    assert second["reporting"]["formats"] == ["json", "csv"]

    for path, original_content in original_files.items():
        assert path.read_bytes() == original_content

@pytest.mark.parametrize(
    "environment",
    [
        "unknown",
        "",
        "../staging",
        None,
        ["staging"]
    ],
    ids=[
        "unknown-environment",
        "empty-environment",
        "path-traversal",
        "null-environment",
        "list-environment"
    ]
)
def test_invalid_environment(tmp_path, environment):

    with pytest.raises(
        ConfigurationError,
        match="Unsupported environment"
    ):
        load_configuration(
            environment,
            base_path=tmp_path / "missing.yaml"
        )

@pytest.mark.parametrize(
    "overrides",
    [
        [],
        "invalid",
        True
    ],
    ids=["list", "string", "boolean"]
)
def test_invalid_runtime_override_type(
    temporary_config,
    overrides
):

    with pytest.raises(
        ConfigurationError,
        match="Runtime overrides must be a mapping"
    ):
        load_configuration(
            "staging",
            runtime_overrides=overrides,
            base_path=temporary_config
        )

@pytest.mark.parametrize(
    "layer",
    ["base", "environment"]
)
def test_missing_configuration_file(
    temporary_config,
    layer
):

    if layer == "base":
        target = temporary_config
    else:
        target = (
            temporary_config.parent
            / "environments"
            / "staging.yaml"
        )

    target.unlink()

    with pytest.raises(
        ConfigurationError,
        match="Configuration file not found"
    ) as error:

        load_configuration(
            "staging",
            base_path=temporary_config
        )

    assert str(target) in str(error.value)

    assert isinstance(
        error.value.__cause__,
        FileNotFoundError
    )

@pytest.mark.parametrize(
    "layer",
    ["base", "environment"]
)
@pytest.mark.parametrize(
    "content,expected_error",
    [
        (
            b"browser: [chromium",
            "Invalid configuration file"
        ),
        (
            b"\xff\xfe\xff",
            "Invalid configuration file encoding"
        )
    ],
    ids=["malformed-yaml", "invalid-encoding"]
)
def test_corrupted_configuration_file(
    temporary_config,
    layer,
    content,
    expected_error
):

    if layer == "base":
        target = temporary_config
    else:
        target = (
            temporary_config.parent
            / "environments"
            / "staging.yaml"
        )

    target.write_bytes(content)

    with pytest.raises(
        ConfigurationError,
        match=expected_error
    ) as error:

        load_configuration(
            "staging",
            base_path=temporary_config
        )

    assert str(target) in str(error.value)

def test_configuration_permission_error(
    temporary_config,
    monkeypatch
):

    def denied_read(self, *args, **kwargs):
        raise PermissionError("Simulated access denied")

    monkeypatch.setattr(
        Path,
        "read_text",
        denied_read
    )

    with pytest.raises(
        ConfigurationError,
        match="Cannot read configuration file"
    ) as error:

        load_configuration(
            "staging",
            base_path=temporary_config
        )

    assert isinstance(
        error.value.__cause__,
        PermissionError
    )

def test_environment_file_mismatch(temporary_config):

    environment_path = (
        temporary_config.parent
        / "environments"
        / "development.yaml"
    )

    environment_path.write_text(
        "environment: staging\n",
        encoding="utf-8"
    )

    with pytest.raises(
        ConfigurationError,
        match="Environment configuration mismatch"
    ):
        load_configuration(
            "development",
            base_path=temporary_config
        )


def test_runtime_environment_change(temporary_config):

    with pytest.raises(
        ConfigurationError,
        match="Runtime overrides cannot change"
    ):
        load_configuration(
            "development",
            runtime_overrides={
                "environment": "production"
            },
            base_path=temporary_config
        )

def test_invalid_base_cannot_be_repaired(
    temporary_config
):

    base = yaml.safe_load(
        temporary_config.read_text(encoding="utf-8")
    )

    base["browser"]["timeout"] = -100

    temporary_config.write_text(
        yaml.safe_dump(base),
        encoding="utf-8"
    )

    with pytest.raises(
        ConfigurationError,
        match="browser.timeout must be at least 1"
    ):
        load_configuration(
            "development",
            base_path=temporary_config
        )


def test_invalid_environment_cannot_be_repaired(
    temporary_config
):

    environment_path = (
        temporary_config.parent
        / "environments"
        / "development.yaml"
    )

    environment_path.write_text(
        "environment: development\n"
        "browser:\n"
        "  timeout: -100\n",
        encoding="utf-8"
    )

    with pytest.raises(
        ConfigurationError,
        match="browser.timeout must be at least 1"
    ):
        load_configuration(
            "development",
            runtime_overrides={
                "browser": {
                    "timeout": 10000
                }
            },
            base_path=temporary_config
        )

def test_invalid_runtime_configuration(
    temporary_config
):

    with pytest.raises(
        ConfigurationError,
        match="browser.timeout must be int"
    ):
        load_configuration(
            "staging",
            runtime_overrides={
                "browser": {
                    "timeout": True
                }
            },
            base_path=temporary_config
        )