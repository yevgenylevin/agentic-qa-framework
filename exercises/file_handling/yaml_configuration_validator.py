
import re
from collections.abc import Set
from ipaddress import ip_address
from typing import Any
from urllib.parse import urlsplit

from exercises.api_testing.retry_policy import RetryPolicy
from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError
)

from exercises.file_handling.configuration_constraints import (
    DEFAULT_DATABASE_CREATE_IF_MISSING,
    DEFAULT_DATABASE_PATH,
    DEFAULT_DATABASE_TIMEOUT_SECONDS,
    MIN_BROWSER_TIMEOUT_MS,
    MAX_BROWSER_TIMEOUT_MS,
    MIN_RETRIES,
    MAX_RETRIES,
    SUPPORTED_BROWSERS,
    SUPPORTED_ENVIRONMENTS,
    validate_database_path,
    validate_database_timeout,
)

_CREDENTIAL_NAME_PATTERN = re.compile(
    r"[A-Za-z_][A-Za-z0-9_]*"
)
_AUTHENTICATION_MODES = {
    "none",
    "basic",
    "api_key",
    "bearer",
}


def require_fields(
    value: Any,
    expected_fields: set[str],
    path: str,
    *,
    optional_fields: set[str] | None = None,
) -> None:

    if not isinstance(value, dict):
        raise ConfigurationError(
            f"{path} must be a mapping"
        )

    actual_fields = set(value)
    optional_fields = optional_fields or set()

    missing = expected_fields - actual_fields
    unexpected = actual_fields - expected_fields - optional_fields

    if missing:
        raise ConfigurationError(
            f"{path}: missing fields: {sorted(missing)}"
        )

    if unexpected:
        raise ConfigurationError(
            f"{path}: unexpected fields: "
            f"{sorted(unexpected, key=str)}"
        )


def require_type(
    value: Any,
    expected_type: type,
    path: str
) -> None:

    if type(value) is not expected_type:
        raise ConfigurationError(
            f"{path} must be {expected_type.__name__}, "
            f"got {type(value).__name__}"
        )


def require_text(value: Any, path: str) -> None:

    require_type(value, str, path)

    if not value.strip():
        raise ConfigurationError(
            f"{path} must not be empty"
        )


def validate_api_authentication_configuration(
    configuration: Any,
) -> None:
    require_type(
        configuration,
        dict,
        "api.authentication",
    )
    if "mode" not in configuration:
        raise ConfigurationError(
            "api.authentication is missing the mode field"
        )

    mode = configuration["mode"]
    if not isinstance(mode, str):
        raise ConfigurationError(
            "api.authentication.mode must be a string"
        )
    if mode not in _AUTHENTICATION_MODES:
        raise ConfigurationError(
            "api.authentication.mode is unsupported"
        )

    credential_fields: tuple[str, ...]
    if mode == "basic":
        required_fields = {
            "mode",
            "username_credential_name",
            "password_credential_name",
        }
        credential_fields = (
            "username_credential_name",
            "password_credential_name",
        )
    elif mode == "api_key":
        required_fields = {"mode", "credential_name"}
        credential_fields = ("credential_name",)
        require_fields(
            configuration,
            required_fields,
            "api.authentication",
            optional_fields={"header_name"},
        )
        if "header_name" in configuration:
            require_text(
                configuration["header_name"],
                "api.authentication.header_name",
            )
    elif mode == "bearer":
        required_fields = {"mode", "credential_name"}
        credential_fields = ("credential_name",)
    else:
        required_fields = {"mode"}
        credential_fields = ()

    if mode != "api_key":
        require_fields(
            configuration,
            required_fields,
            "api.authentication",
        )

    for field in credential_fields:
        path = f"api.authentication.{field}"
        value = configuration[field]
        require_text(value, path)
        if not _CREDENTIAL_NAME_PATTERN.fullmatch(value):
            raise ConfigurationError(
                f"{path} must be an environment credential name"
            )


def require_choice(
    value: Any,
    allowed: Set[str],
    path: str
) -> None:

    require_type(value, str, path)

    if value not in allowed:
        raise ConfigurationError(
            f"{path} has unsupported value: {value!r}. "
            f"Allowed values: {sorted(allowed)}"
        )


def require_integer(
    value: Any,
    minimum: int,
    path: str,
    *,
    maximum: int | None = None,
) -> None:

    require_type(value, int, path)

    if value < minimum:
        raise ConfigurationError(
            f"{path} must be at least {minimum}, "
            f"got {value}"
        )

    if maximum is not None and value > maximum:
        raise ConfigurationError(
            f"{path} must be at most {maximum}, "
            f"got {value}"
        )


def require_url(value: Any, path: str) -> None:

    require_text(value, path)

    try:
        parsed = urlsplit(value)

        if parsed.scheme not in {"http", "https"}:
            raise ConfigurationError(
                f"{path} must use HTTP or HTTPS"
            )

        if not parsed.hostname:
            raise ConfigurationError(
                f"{path} must contain a hostname"
            )

        # Accessing port also validates its format and range.
        _ = parsed.port

    except ValueError as error:
        raise ConfigurationError(
            f"{path} contains an invalid URL"
        ) from error


def validate_authenticated_api_transport(
    base_url: str,
    verify_ssl: bool,
    allow_insecure_loopback: bool,
) -> None:
    if not verify_ssl:
        raise ValueError("Strategy authentication requires verify_ssl=True")

    parsed = urlsplit(base_url)
    if parsed.scheme == "https":
        return

    hostname = parsed.hostname
    if allow_insecure_loopback and parsed.scheme == "http" and hostname:
        literal = f"[{hostname}]" if ":" in hostname else hostname
        authority = parsed.netloc.lower()
        host_matches = authority == literal or (
            authority.startswith(f"{literal}:")
            and parsed.port is not None
        )
        if host_matches and "%" not in hostname:
            try:
                loopback = ip_address(hostname).is_loopback
            except ValueError:
                loopback = False
            if loopback:
                return

    raise ValueError(
        "Strategy authentication requires HTTPS unless HTTP is explicitly "
        "enabled for a literal loopback IP address"
    )


def validate_configured_api_transport(api: dict[str, Any]) -> None:
    allow_insecure_loopback = api.get("allow_insecure_loopback", False)
    require_type(allow_insecure_loopback, bool, "api.allow_insecure_loopback")
    authentication = api.get("authentication")
    if authentication is not None and authentication["mode"] != "none":
        require_url(api["base_url"], "api.base_url")
        try:
            validate_authenticated_api_transport(
                api["base_url"], api["verify_ssl"], allow_insecure_loopback
            )
        except ValueError as error:
            raise ConfigurationError(f"api: {error}") from None


def build_api_retry_policy(configuration: Any) -> RetryPolicy:
    require_fields(
        configuration, set(), "api.retry_policy",
        optional_fields={"max_retries", "base_delay", "max_delay", "jitter"},
    )
    try:
        return RetryPolicy(**configuration)
    except (TypeError, ValueError) as error:
        raise ConfigurationError(f"api.retry_policy: {error}") from None


def validate_database_configuration(configuration: Any) -> None:
    require_fields(configuration, set(), "database", optional_fields={"path", "timeout", "create_if_missing"})
    path = configuration.get("path", DEFAULT_DATABASE_PATH)
    create_if_missing = configuration.get("create_if_missing", DEFAULT_DATABASE_CREATE_IF_MISSING)
    require_text(path, "database.path")
    require_type(create_if_missing, bool, "database.create_if_missing")
    try:
        validate_database_path(path, create_if_missing=create_if_missing)
    except ValueError as error:
        raise ConfigurationError(f"database: {error}") from None
    try:
        validate_database_timeout(configuration.get("timeout", DEFAULT_DATABASE_TIMEOUT_SECONDS))
    except (TypeError, ValueError) as error:
        raise ConfigurationError(f"database.{error}") from None


def validate_configuration(configuration: dict) -> None:

    require_fields(
        configuration,
        {
            "project",
            "environment",
            "browser",
            "api",
            "execution",
            "reporting"
        },
        "configuration",
        optional_fields={"database"},
    )

    if "database" in configuration:
        validate_database_configuration(configuration["database"])

    project = configuration["project"]

    require_fields(
        project,
        {"name", "version"},
        "project"
    )

    require_text(project["name"], "project.name")
    require_text(project["version"], "project.version")

    require_choice(
        configuration["environment"],
        SUPPORTED_ENVIRONMENTS,
        "environment"
    )

    browser = configuration["browser"]

    require_fields(
        browser,
        {"name", "headless", "timeout"},
        "browser"
    )

    require_choice(
        browser["name"],
        SUPPORTED_BROWSERS,
        "browser.name"
    )

    require_type(
        browser["headless"], bool, "browser.headless"
    )

    require_integer(
        browser["timeout"],
        MIN_BROWSER_TIMEOUT_MS,
        "browser.timeout",
        maximum=MAX_BROWSER_TIMEOUT_MS,
    )

    api = configuration["api"]

    require_fields(
        api,
        {"base_url", "timeout", "verify_ssl"},
        "api",
        optional_fields={"authentication", "allow_insecure_loopback", "retry_policy"},
    )

    require_url(api["base_url"], "api.base_url")
    require_integer(api["timeout"], 1, "api.timeout")
    require_type(api["verify_ssl"], bool, "api.verify_ssl")
    if "authentication" in api:
        validate_api_authentication_configuration(
            api["authentication"],
        )
    validate_configured_api_transport(api)
    if "retry_policy" in api:
        build_api_retry_policy(api["retry_policy"])

    execution = configuration["execution"]

    require_fields(
        execution,
        {"retries", "parallel", "max_workers"},
        "execution"
    )

    require_integer(
        execution["retries"],
        MIN_RETRIES,
        "execution.retries",
        maximum=MAX_RETRIES,
    )

    require_type(
        execution["parallel"], bool, "execution.parallel"
    )

    require_integer(
        execution["max_workers"], 1, "execution.max_workers"
    )

    reporting = configuration["reporting"]

    require_fields(
        reporting,
        {"enabled", "formats", "output_directory"},
        "reporting"
    )

    require_type(
        reporting["enabled"], bool, "reporting.enabled"
    )

    formats = reporting["formats"]

    require_type(formats, list, "reporting.formats")

    if not formats:
        raise ConfigurationError(
            "reporting.formats must not be empty"
        )

    for index, report_format in enumerate(formats):

        require_choice(
            report_format,
            {"json", "csv"},
            f"reporting.formats[{index}]"
        )

    if len(formats) != len(set(formats)):
        raise ConfigurationError(
            "reporting.formats contains duplicate values"
        )

    require_text(
        reporting["output_directory"],
        "reporting.output_directory"
    )
