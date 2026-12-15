import json
import subprocess
import traceback
from contextlib import nullcontext
from unittest.mock import Mock

import pytest
from requests import Response
from requests.exceptions import TooManyRedirects

from exercises.api_testing.authentication import BearerTokenAuthStrategy
from exercises.api_testing.http_exceptions import HttpTransportError
from exercises.file_handling.yaml_strict_parser import parse_configuration
from exercises.gad import environment as docker_module
from exercises.gad.accounts import provision_account
from exercises.gad.dataset import DEFAULT_FINGERPRINT, DEFAULT_RESTORE, DefaultDataset
from exercises.gad.environment import RUN_LABEL, DisposableGad, GadError


CONTAINER_ID = "a" * 64
IMAGE_ID = "sha256:" + "b" * 64
LOCAL_PIPE = "npipe:////./pipe/dockerDesktopLinuxEngine"


@pytest.fixture
def fake_clock(monkeypatch):
    clock = Mock()
    clock.now = 0.0
    monkeypatch.setattr(docker_module, "monotonic", lambda: clock.now)

    def advance(seconds):
        clock.now += seconds

    monkeypatch.setattr(docker_module, "sleep", advance)
    return clock


class DockerDouble:
    def __init__(self, environment):
        self.commands = []
        self.endpoint = LOCAL_PIPE
        self.bound_endpoints = []
        self.context_env = None
        self.present = False
        self.start_error = False
        self.create_timeout = False
        self.record = {
            "Id": CONTAINER_ID,
            "Name": f"/{environment.name}",
            "Image": IMAGE_ID,
            "Config": {"Image": environment.image, "Labels": {RUN_LABEL: environment.run_id}},
            "HostConfig": {
                "ReadonlyRootfs": False, "PublishAllPorts": False, "NetworkMode": "bridge",
                "RestartPolicy": {"Name": "no"},
                "PortBindings": {"3000/tcp": [{"HostIp": "127.0.0.1", "HostPort": ""}]},
            },
            "NetworkSettings": {"Ports": {
                "3000/tcp": [{"HostIp": "127.0.0.1", "HostPort": "48001"}], "3010/tcp": None,
            }},
            "Mounts": [],
            "State": {"Running": True},
        }

    def run(self, command, *, timeout, **options):
        assert 0 < timeout <= 20
        assert command[0] == "docker" and not options.get("shell")
        if command[1] == "context":
            assert command[2:] == ["inspect", "--format", "{{.Endpoints.docker.Host}}"]
            self.context_env = options["env"]
            return subprocess.CompletedProcess(command, 0, self.endpoint, "")
        assert command[1:3] == ["--host", self.endpoint]
        self.bound_endpoints.append(command[2])
        assert not docker_module._DOCKER_CONNECTION_OVERRIDES.intersection(options["env"])
        command = [command[0], *command[3:]]
        self.commands.append(command[1:])
        operation = command[1]
        if operation == "inspect":
            if command[3] == "image":
                return subprocess.CompletedProcess(command, 0, json.dumps([
                    {"Id": IMAGE_ID, "Os": "linux", "Architecture": "amd64"},
                ]), "")
            if not self.present:
                return subprocess.CompletedProcess(command, 1, "", "Error: No such object: test")
            return subprocess.CompletedProcess(command, 0, json.dumps([self.record]), "")
        if operation == "create":
            assert "127.0.0.1::3000/tcp" in command
            assert "--restart=no" in command and "--pull=never" in command
            self.present = True
            if self.create_timeout:
                raise subprocess.TimeoutExpired(command, timeout)
            return subprocess.CompletedProcess(command, 0, CONTAINER_ID, "")
        if operation == "start" and self.start_error:
            return subprocess.CompletedProcess(command, 1, "", "daemon detail")
        if operation == "rm":
            assert command[2:] == ["--force", CONTAINER_ID]
            self.present = False
        return subprocess.CompletedProcess(command, 0, CONTAINER_ID, "")


@pytest.fixture
def managed_environment(monkeypatch):
    environment = DisposableGad()
    docker = DockerDouble(environment)
    monkeypatch.setattr(docker_module.subprocess, "run", docker.run)
    http = Mock()
    http.get.return_value = response(200, {"response": "pong"})
    monkeypatch.setattr(environment, "client", lambda: nullcontext(http))
    return environment, docker, http


def response(status, payload):
    result = Response()
    result.status_code = status
    result._content = json.dumps(payload).encode()
    result._content_consumed = True
    return result


def test_owned_container_is_cleaned_after_fixture_exception(managed_environment):
    environment, docker, _ = managed_environment
    with pytest.raises(RuntimeError, match="fixture failure"):
        with environment:
            assert environment.base_url == "http://127.0.0.1:48001"
            raise RuntimeError("fixture failure")
    assert not docker.present


def test_disposable_gad_image_and_platform_come_from_compose(monkeypatch):
    monkeypatch.setenv("QA_GAD_IMAGE", "synthetic.invalid/gad:other")
    monkeypatch.setenv("QA_GAD_PLATFORM", "linux/arm64")
    service = parse_configuration(
        docker_module.COMPOSE_PATH.read_text(encoding="utf-8")
    )["services"]["gad"]

    environment = DisposableGad()

    assert environment.image == service["image"]
    assert environment.platform == service["platform"]


@pytest.mark.parametrize("endpoint,override", [
    ("unix:///run/user/1000/docker.sock", "DOCKER_HOST"),
    (LOCAL_PIPE, "DOCKER_CONTEXT"),
])
def test_local_docker_endpoint_stays_pinned(managed_environment, monkeypatch, endpoint, override):
    environment, docker, _ = managed_environment
    docker.endpoint = endpoint
    selection = endpoint if override == "DOCKER_HOST" else "desktop-linux"
    monkeypatch.setenv(override, selection)
    with environment:
        assert docker.context_env[override] == selection
        monkeypatch.setenv("DOCKER_HOST", "tcp://unrelated.invalid:2375")
        monkeypatch.setenv("DOCKER_CONTEXT", "some-other-context")
        environment.verify_ownership()
    assert set(docker.bound_endpoints) == {endpoint}
    assert docker.commands[-1] == ["rm", "--force", CONTAINER_ID]


@pytest.mark.parametrize("endpoint,override", [
    ("tcp://remote-docker.invalid:2375", "DOCKER_HOST"),
    ("ssh://remote-docker.invalid", "DOCKER_CONTEXT"),
    ("npipe:////remote-docker/pipe/docker_engine", "DOCKER_CONTEXT"),
])
def test_remote_docker_endpoint_is_rejected_before_daemon_commands(
    managed_environment, monkeypatch, endpoint, override,
):
    environment, docker, http = managed_environment
    docker.endpoint = endpoint
    monkeypatch.setenv(override, endpoint if override == "DOCKER_HOST" else "remote")
    with pytest.raises(GadError, match="requires a local Docker"), environment:
        pytest.fail("remote daemon was accepted")
    assert docker.commands == []
    http.get.assert_not_called()


@pytest.mark.parametrize("unsafe", ["image", "external", "reserved", "websocket", "mount"])
def test_environment_rejects_unsafe_inspection_before_http(managed_environment, unsafe):
    environment, docker, http = managed_environment
    bindings = docker.record["NetworkSettings"]["Ports"]
    if unsafe == "image":
        docker.record["Image"] = "wrong image"
    elif unsafe == "external":
        bindings["3000/tcp"][0]["HostIp"] = "0.0.0.0"
    elif unsafe == "reserved":
        bindings["3000/tcp"][0]["HostPort"] = "3000"
    elif unsafe == "websocket":
        bindings["3010/tcp"] = [{"HostIp": "127.0.0.1", "HostPort": "48002"}]
    else:
        docker.record["Mounts"] = [{"RW": True}]
    with pytest.raises(GadError), environment:
        pytest.fail("unsafe environment was used")
    http.get.assert_not_called()
    assert not docker.present


def test_unsafe_ownership_blocks_cleanup(managed_environment):
    environment, docker, http = managed_environment
    docker.record["Config"]["Labels"][RUN_LABEL] = "another run"
    with pytest.raises(GadError, match="ownership"), environment:
        pytest.fail("unowned environment was used")
    assert not any(command[0] in ("start", "rm") for command in docker.commands)
    http.get.assert_not_called()


@pytest.mark.parametrize("failure", ["start_error", "create_timeout"])
def test_startup_failures_remove_only_the_owned_container(managed_environment, failure):
    environment, docker, _ = managed_environment
    setattr(docker, failure, True)
    with pytest.raises(GadError, match="failed|timed out"), environment:
        pytest.fail("failed startup yielded an environment")
    assert not docker.present


def test_readiness_timeout_is_bounded_and_cleans_up(managed_environment, fake_clock):
    environment, docker, http = managed_environment
    http.get.side_effect = HttpTransportError("unavailable")
    with pytest.raises(GadError, match="HTTP-ready"), environment:
        pytest.fail("unready environment was used")
    assert fake_clock.now == 60
    assert not docker.present


@pytest.fixture
def dataset_double():
    environment = Mock(spec=DisposableGad)
    environment.database_fingerprint.return_value = DEFAULT_FINGERPRINT
    http = Mock()
    references = {
        "/api/book-authors": list(range(58)), "/api/book-genres": list(range(45)),
        "/api/book-shop-roles": [1, 2, 4, 8, 16],
        "/api/book-shop-order-statuses": [1, 5, 10, 20, 30, 40, 99],
    }

    def get(path):
        if path == DEFAULT_RESTORE:
            return response(201, {"entities": {"books": 77}})
        return response(200, [{"id": number} for number in references[path]])

    http.get.side_effect = get
    environment.client.return_value = nullcontext(http)
    return DefaultDataset(environment), environment, http


def test_restore_refuses_unverified_dataset_or_unapproved_path(dataset_double):
    dataset, _, http = dataset_double
    with pytest.raises(GadError, match="previously verified"):
        dataset.restore()
    with pytest.raises(GadError, match="allowlist"):
        dataset.restore("/api/restoreDB?unexpected=true")
    http.get.assert_not_called()


def test_restore_checks_ownership_before_destructive_get(dataset_double):
    dataset, environment, http = dataset_double
    dataset.verify()
    http.get.reset_mock()
    environment.verify_ownership.side_effect = GadError("ownership failed")
    with pytest.raises(GadError, match="ownership"):
        dataset.restore()
    http.get.assert_not_called()
    with pytest.raises(GadError, match="readiness"):
        dataset.begin_mutation()


def test_mutation_ownership_failure_revokes_readiness_and_restore(dataset_double):
    dataset, environment, http = dataset_double
    dataset.verify()
    http.get.reset_mock()
    environment.verify_ownership.side_effect = GadError("ownership failed")
    with pytest.raises(GadError, match="ownership"):
        dataset.begin_mutation()

    environment.verify_ownership.reset_mock(side_effect=True)
    with pytest.raises(GadError, match="readiness"):
        dataset.begin_mutation()
    with pytest.raises(GadError, match="previously verified"):
        dataset.restore()
    environment.verify_ownership.assert_not_called()
    http.get.assert_not_called()


def test_restore_polls_persistence_without_repeating_the_get(dataset_double, fake_clock):
    dataset, environment, http = dataset_double
    dataset.verify()
    dataset.begin_mutation()
    environment.database_fingerprint.side_effect = ["previous", "previous", DEFAULT_FINGERPRINT]
    dataset.restore()
    dataset.require_ready()
    assert fake_clock.now == 0.5
    assert [call.args for call in http.get.call_args_list].count((DEFAULT_RESTORE,)) == 1


def test_restore_transport_failure_prevents_further_mutations(dataset_double):
    dataset, _, http = dataset_double
    dataset.verify()
    http.get.reset_mock(side_effect=True)
    http.get.side_effect = HttpTransportError("timeout")
    with pytest.raises(GadError, match="restore transport"):
        dataset.restore()
    with pytest.raises(GadError, match="readiness"):
        dataset.begin_mutation()
    with pytest.raises(GadError, match="previously verified"):
        dataset.restore()
    http.get.assert_called_once_with(DEFAULT_RESTORE)


def test_dataset_timeout_blocks_provisioning(dataset_double, fake_clock):
    dataset, environment, http = dataset_double
    environment.database_fingerprint.return_value = "wrong seed"
    with pytest.raises(GadError, match="fingerprint"):
        dataset.verify()
    with pytest.raises(GadError, match="readiness"), provision_account(dataset):
        pytest.fail("account provisioning ran on the wrong dataset")
    assert fake_clock.now == 30
    http.get.assert_not_called()
    http.request.assert_not_called()


def test_provisioning_uses_bearer_and_hides_credential_data(dataset_double, fake_clock):
    dataset, environment, _ = dataset_double
    public, authenticated = Mock(), Mock()
    environment.client.side_effect = [nullcontext(public), nullcontext(authenticated)]
    token = "synthetic-bearer-test-value"
    public.request.side_effect = [response(201, {"id": 50, "password": "registration-echo"}),
                                  response(200, {"access_token": token})]
    authenticated.request.side_effect = [response(200, {}), response(201, {"id": 6}),
                                         response(200, {"id": 6, "user_id": 50, "role_id": 2})]
    authenticated.get.side_effect = [response(404, {}), response(200, {"id": 6, "user_id": 50})]
    dataset._ready = dataset._may_restore = True
    dataset.restore = Mock()
    with provision_account(dataset) as account:
        assert (account.user_id, account.shop_account_id, account.role_id) == (50, 6, 2)
        auth = environment.client.call_args.args[0]
        assert isinstance(auth, BearerTokenAuthStrategy)
        password = public.request.call_args_list[0].kwargs["json"]["password"]
        assert all(secret not in repr(account) + repr(auth) for secret in (token, password, "registration-echo"))
    assert [call.args[1] for call in authenticated.request.call_args_list] == [
        "/api/login", "/api/book-shop-accounts", "/api/book-shop-authorize",
    ]
    assert fake_clock.now == 0.25
    dataset.restore.assert_called_once()


def test_registration_failure_redacts_response_and_still_restores(dataset_double):
    dataset, _, http = dataset_double
    dataset.verify()
    dataset.restore = Mock()
    http.request.return_value = response(422, {"password": "registration-echo", "token": "token-echo"})
    with pytest.raises(GadError, match="HTTP 422") as caught, provision_account(dataset):
        pytest.fail("failed registration yielded an account")
    display = "".join(traceback.TracebackException.from_exception(caught.value).format())
    assert "registration-echo" not in display and "token-echo" not in display
    dataset.restore.assert_called_once()


def test_native_requests_failure_is_sanitized_during_registration(dataset_double):
    dataset, _, http = dataset_double
    dataset.verify()
    dataset.restore = Mock()
    marker = "synthetic-credential-in-requests-exception"
    http.request.side_effect = TooManyRedirects(marker)
    with pytest.raises(GadError, match="POST /api/users did not return a usable response") as caught:
        with provision_account(dataset):
            pytest.fail("failed registration yielded an account")
    display = "".join(traceback.TracebackException.from_exception(caught.value).format())
    assert marker not in str(caught.value) and marker not in display
    dataset.restore.assert_called_once()
