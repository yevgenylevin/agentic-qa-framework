"""Own one disposable Docker container and its loopback HTTP endpoint."""

import json
import os
import re
import subprocess
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from time import monotonic, sleep
from typing import Self
from uuid import uuid4

import requests

from exercises.api_testing.authentication import AuthenticationStrategy
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import HttpTransportError
from exercises.api_testing.retry_policy import RetryPolicy
from exercises.file_handling.yaml_strict_parser import parse_configuration


COMPOSE_PATH = Path(__file__).resolve().parents[2] / "tools" / "gad" / "compose.yaml"
RUN_LABEL = "agentic-qa.gad.run"
CONTAINER_PORT = "3000/tcp"
LOCALHOST = "127.0.0.1"
_CONTAINER_ID = re.compile(r"[0-9a-f]{64}")
_LOCAL_DOCKER_ENDPOINT = re.compile(
    r"unix:///(?!/)[^\s?#\\]+|npipe:////\./pipe/[A-Za-z0-9_.-]+"
)
_DOCKER_CONNECTION_OVERRIDES = {
    "DOCKER_CONTEXT", "DOCKER_HOST", "DOCKER_TLS", "DOCKER_TLS_VERIFY", "DOCKER_CERT_PATH",
}


class GadError(RuntimeError):
    """A GAD setup, operation, or cleanup failure with safe diagnostic text."""


@contextmanager
def finish_gad_operation(cleanup: Callable[[], None], failure_message: str) -> Iterator[None]:
    """Run cleanup once, retaining the original exceptions if both stages fail."""
    primary: BaseException | None = None
    try:
        yield
    except BaseException as error:
        primary = error
        raise
    finally:
        try:
            cleanup()
        except BaseException as error:
            if primary is None:
                raise
            raise BaseExceptionGroup(failure_message, [primary, error]) from None


def wait_until(check: Callable[[float], bool], timeout: float, failure: str) -> None:
    """Poll a read-only condition, passing each attempt its remaining budget."""
    deadline = monotonic() + timeout
    while (remaining := deadline - monotonic()) > 0:
        if check(remaining) and monotonic() < deadline:
            return
        sleep(max(0, min(0.25, deadline - monotonic())))
    raise GadError(failure)


class DisposableGad:
    """Start the Compose-pinned image on a Docker-assigned localhost port."""

    def __init__(self) -> None:
        service = parse_configuration(COMPOSE_PATH.read_text(encoding="utf-8"))["services"]["gad"]
        self.image = service["image"]
        self.platform = service["platform"]
        if not re.fullmatch(r"[a-z0-9./_-]+@sha256:[0-9a-f]{64}", self.image):
            raise GadError("GAD Compose image must be pinned by SHA-256 digest")
        self.run_id = uuid4().hex
        self.name = f"agentic-qa-gad-smoke-{self.run_id}"
        self._id: str | None = None
        self._image_id: str | None = None
        self._port: int | None = None
        self._docker_host: str | None = None
        self._docker_env: dict[str, str] = {}

    @property
    def base_url(self) -> str:
        if self._port is None:
            raise GadError("Disposable GAD has no verified host port")
        return f"http://{LOCALHOST}:{self._port}"

    @staticmethod
    def _run_docker(
        *args: str, env: dict[str, str], host: str | None = None,
        timeout: float = 20, missing_ok: bool = False,
    ) -> str | None:
        command = ["docker", "--host", host, *args] if host else ["docker", *args]
        try:
            result = subprocess.run(
                command, env=env, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=timeout, check=False,
            )
        except subprocess.TimeoutExpired:
            raise GadError(f"Docker {args[0]} timed out") from None
        except OSError:
            raise GadError("Docker CLI is required for the GAD integration suite") from None
        if result.returncode != 0:
            if missing_ok and re.search(r"no such (object|container):", result.stderr, re.I):
                return None
            raise GadError(f"Docker {args[0]} failed (exit {result.returncode})")
        return result.stdout.strip()

    def _bind_local_docker(self) -> None:
        # Context inspection reads CLI metadata without connecting to the daemon.
        # Let the installed CLI resolve context, config, and environment precedence.
        env = dict(os.environ)
        host = self._run_docker("context", "inspect", "--format", "{{.Endpoints.docker.Host}}", env=env)
        if host is None or not _LOCAL_DOCKER_ENDPOINT.fullmatch(host):
            raise GadError("GAD requires a local Docker Unix socket or Windows named pipe")
        self._docker_host = host
        self._docker_env = {
            key: value for key, value in env.items() if key.upper() not in _DOCKER_CONNECTION_OVERRIDES
        }

    def _docker(self, *args: str, timeout: float = 20, missing_ok: bool = False) -> str | None:
        if self._docker_host is None:
            raise GadError("The local Docker endpoint has not been verified")
        return self._run_docker(
            *args, env=self._docker_env, host=self._docker_host, timeout=timeout, missing_ok=missing_ok,
        )

    def _inspect(self, kind: str, target: str, *, missing_ok: bool = False) -> dict | None:
        output = self._docker("inspect", "--type", kind, target, missing_ok=missing_ok)
        if output is None:
            return None
        try:
            (record,) = json.loads(output)
            if isinstance(record, dict):
                return record
        except (TypeError, ValueError):
            pass
        raise GadError(f"Docker returned invalid {kind} inspection data")

    def _owned(self, *, missing_ok: bool = False) -> dict | None:
        record = self._inspect("container", self._id or self.name, missing_ok=missing_ok)
        if record is None:
            return None
        container_id = record.get("Id", "")
        if (
            not _CONTAINER_ID.fullmatch(container_id)
            or self._id not in (None, container_id)
            or record.get("Name") != f"/{self.name}"
            or (record.get("Config", {}).get("Labels") or {}).get(RUN_LABEL) != self.run_id
        ):
            raise GadError("Docker container ownership could not be verified")
        return record

    def verify_ownership(self) -> None:
        """Verify the exact running container and its only published port."""
        record = self._owned()
        if self._id is None or record is None:
            raise GadError("Disposable GAD has no verified container ID")
        config, host = record["Config"], record["HostConfig"]
        if record.get("Image") != self._image_id or config.get("Image") != self.image:
            raise GadError("Disposable GAD image does not match the Compose pin")
        if (
            record.get("Mounts") != [] or host.get("Binds")
            or host.get("ReadonlyRootfs") is not False
            or host.get("NetworkMode") != "bridge"
            or host.get("PublishAllPorts") is not False
            or host.get("RestartPolicy", {}).get("Name") != "no"
            or record.get("State", {}).get("Running") is not True
        ):
            raise GadError("Disposable GAD has unexpected storage, network, or lifecycle settings")
        bindings = host.get("PortBindings") or {}
        published = {
            port: targets for port, targets in (record["NetworkSettings"].get("Ports") or {}).items()
            if targets
        }
        if set(bindings) != {CONTAINER_PORT} or set(published) != {CONTAINER_PORT}:
            raise GadError("Disposable GAD must publish only its HTTP port")
        requested, actual = bindings[CONTAINER_PORT], published[CONTAINER_PORT]
        if len(requested) != 1 or len(actual) != 1 or any(
            entry.get("HostIp") != LOCALHOST for entry in (requested[0], actual[0])
        ):
            raise GadError("Disposable GAD port must be bound exclusively to 127.0.0.1")
        port = actual[0].get("HostPort", "")
        if (
            not re.fullmatch(r"[0-9]{1,5}", port)
            or not 1 <= int(port) <= 65535 or int(port) == 3000
            or requested[0].get("HostPort") not in ("", "0", port)
            or self._port not in (None, int(port))
        ):
            raise GadError("Disposable GAD has an unexpected or reserved host port")
        self._port = int(port)

    def client(self, auth: AuthenticationStrategy | None = None) -> HttpClient:
        def local_session() -> requests.Session:
            session = requests.Session()
            session.trust_env = False
            session.max_redirects = 0
            return session

        return HttpClient(
            self.base_url, timeout=(1, 5), session_factory=local_session,
            authentication_strategy=auth, allow_insecure_loopback=True,
            retry_policy=RetryPolicy(max_retries=0),
        )

    def database_fingerprint(self, timeout: float) -> str:
        if self._id is None or self._port is None:
            raise GadError("Database inspection requires a verified disposable GAD")
        output = self._docker("exec", self._id, "sha256sum", "/usr/src/app/db/db.json", timeout=timeout)
        digest = (output or "").partition(" ")[0]
        if not _CONTAINER_ID.fullmatch(digest):
            raise GadError("GAD database fingerprint was unavailable")
        return digest

    def _wait_for_http(self) -> None:
        with self.client() as client:
            def available(remaining: float) -> bool:
                try:
                    timeout = min(2.0, remaining / 2)
                    with client.get("/api/ping", timeout=(timeout, timeout)) as response:
                        return response.status_code == 200 and response.json().get("response") == "pong"
                except (HttpTransportError, AttributeError, ValueError):
                    return False

            wait_until(available, 60, "Disposable GAD did not become HTTP-ready")

    def __enter__(self) -> Self:
        if self._docker_host is not None:
            raise GadError("A disposable GAD manager is single-use")
        self._bind_local_docker()
        try:
            image = self._inspect("image", self.image)
        except GadError as error:
            raise GadError(f"Pinned GAD image inspection failed. Ensure Docker is running and the Compose image is installed. {error}") from None
        if image is None or f"{image.get('Os')}/{image.get('Architecture')}" != self.platform:
            raise GadError("Installed GAD image does not match the Compose platform")
        self._image_id = image["Id"]
        try:
            container_id = self._docker(
                "create", "--name", self.name, "--label", f"{RUN_LABEL}={self.run_id}",
                "--platform", self.platform, "--network", "bridge", "--restart=no",
                "--publish", f"{LOCALHOST}::{CONTAINER_PORT}", "--pull=never", self.image,
            )
            if container_id is None or not _CONTAINER_ID.fullmatch(container_id):
                raise GadError("Docker create did not return a valid container ID")
            self._id = container_id
            self._owned()
            self._docker("start", container_id)
            self.verify_ownership()
            self._wait_for_http()
        except BaseException as error:
            self._cleanup_after(error)
            raise
        return self

    def _cleanup_after(self, error: BaseException | None) -> None:
        try:
            record = self._owned(missing_ok=True)
            if record is not None:
                self._docker("rm", "--force", record["Id"], missing_ok=True)
        except BaseException as cleanup_error:
            if error is None:
                raise
            raise BaseExceptionGroup(
                "GAD operation and container cleanup failed", [error, cleanup_error]
            ) from None
        finally:
            self._port = None

    def __exit__(self, exc_type, exc, traceback) -> None:
        self._cleanup_after(exc)
