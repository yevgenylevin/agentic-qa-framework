
from pathlib import Path


SUPPORTED_ENVIRONMENTS = frozenset({"development", "staging", "production"})
SUPPORTED_BROWSERS = frozenset({"chromium", "firefox", "webkit"})


# Browser timeout constraints

MILLISECONDS_PER_SECOND = 1000

MIN_BROWSER_TIMEOUT_SECONDS = 1
MAX_BROWSER_TIMEOUT_SECONDS = 300

MIN_BROWSER_TIMEOUT_MS = 1
MAX_BROWSER_TIMEOUT_MS = (
    MAX_BROWSER_TIMEOUT_SECONDS * MILLISECONDS_PER_SECOND
)


# Execution retry constraints

MIN_RETRIES = 0
MAX_RETRIES = 5


# SQLite busy timeout uses signed integer milliseconds.
DEFAULT_DATABASE_PATH = ":memory:"
DEFAULT_DATABASE_TIMEOUT_SECONDS = 5.0
DEFAULT_DATABASE_CREATE_IF_MISSING = False
MAX_DATABASE_TIMEOUT_SECONDS = (2**31 - 1) / MILLISECONDS_PER_SECOND


def validate_database_path(path: str, *, create_if_missing: bool = False) -> None:
    if not path.strip() or "\x00" in path:
        raise ValueError("database must be a nonempty path without NUL characters")
    if path.lower().startswith("file:"):
        raise ValueError("database must be a filesystem path; pass creation policy separately")
    if path == DEFAULT_DATABASE_PATH and create_if_missing:
        raise ValueError("create_if_missing applies only to file-backed databases")


def validate_database_timeout(timeout: int | float) -> None:
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        raise TypeError("timeout must be an integer or float")
    if not 0 <= timeout <= MAX_DATABASE_TIMEOUT_SECONDS:
        raise ValueError(f"timeout must be between 0 and {MAX_DATABASE_TIMEOUT_SECONDS} seconds")


def resolve_database_path(path: str, base_directory: Path) -> str:
    """Anchor regular relative paths without changing absolute paths or the memory sentinel."""
    if path == DEFAULT_DATABASE_PATH:
        return path
    file_path = Path(path)
    if file_path.is_absolute():
        return path
    if file_path.drive or file_path.root:
        raise ValueError("use a fully qualified absolute path or an ordinary relative path")
    return str(base_directory.absolute() / file_path)
