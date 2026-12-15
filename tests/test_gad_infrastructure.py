import json
import os
import subprocess
import sys
import traceback
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import MagicMock, Mock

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
from integration_tests.gad import conftest as gad_fixtures
from integration_tests.gad.conftest import (
    _gad_account_scope,
    authenticated_gad_accounts,
    gad_browser_context,
)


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
    with pytest.raises(ExceptionGroup) as caught, environment:
        pytest.fail("unowned environment was used")
    assert len(caught.value.exceptions) == 2
    assert all(
        isinstance(error, GadError) and "ownership" in str(error)
        for error in caught.value.exceptions
    )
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
    dataset.begin_mutation()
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
    dataset.begin_mutation()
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


@pytest.fixture
def gad_dataset(dataset_double):
    return dataset_double[0]


@pytest.fixture
def gad_environment(dataset_double):
    return dataset_double[1]


@pytest.fixture
def browser():
    return Mock()


@pytest.fixture
def second_account_fault(request, dataset_double, browser, monkeypatch, failure_phase):
    dataset, environment, dataset_http = dataset_double
    dataset.verify()
    environment.base_url = "http://127.0.0.1:48001"
    events: list[str] = []
    problem = GadError(f"synthetic {failure_phase} failure")
    failing_closures = getattr(request, "param", ())

    def resource(name):
        handle = MagicMock()

        def enter(*_):
            events.append(f"open {name}")
            return handle

        handle.__enter__.side_effect = enter
        def close(*_):
            events.append(f"close {name}")
            if name in failing_closures:
                raise RuntimeError(f"synthetic close of {name}")

        handle.__exit__.side_effect = close
        return handle

    browser_a, browser_b = resource("A browser"), resource("B browser")
    browser.new_context.side_effect = [browser_a, browser_b]
    if failure_phase == "browser setup":
        browser_b.new_page.side_effect = problem

    registration_a, registration_b = Mock(status=201), Mock(status=201)
    registration_a.json.return_value = {"id": 101}
    registration_b.json.return_value = {"id": 102}
    monkeypatch.setattr(gad_fixtures, "RegistrationPage", Mock(side_effect=[
        Mock(**{"register.return_value": registration_a}),
        Mock(**{"register.return_value": registration_b}),
    ]))
    for context in (browser_a, browser_b):
        login = Mock(status=302, headers={"location": "/welcome"})
        context.new_page.return_value.request.post.return_value = login
    monkeypatch.setattr(gad_fixtures, "expect", Mock())

    public_a, public_b = resource("A public client"), resource("B public client")
    api_a, api_b = resource("A authenticated client"), resource("B authenticated client")
    public_a.request.side_effect = lambda *_args, **_kwargs: response(200, {"access_token": "synthetic-a"})
    public_b.request.side_effect = lambda *_args, **_kwargs: response(200, {"access_token": "synthetic-b"})
    api_a.get.side_effect = lambda _: response(200, {})
    api_b.get.side_effect = (
        problem if failure_phase == "client validation" else lambda _: response(200, {})
    )
    if failure_phase == "API authentication":
        public_b.request.side_effect = problem

    clients = [public_a, api_a]
    if failure_phase != "browser setup":
        clients.append(public_b)
    if failure_phase in {"client validation", "none"}:
        clients.append(api_b)
    environment.client.side_effect = [*clients, nullcontext(dataset_http), nullcontext(dataset_http)]
    dataset_get = dataset_http.get.side_effect
    dataset_http.get.reset_mock()

    def record_dataset_request(path):
        if path == DEFAULT_RESTORE:
            events.append("restore")
        return dataset_get(path)

    dataset_http.get.side_effect = record_dataset_request
    return events, problem


@pytest.mark.parametrize("failure_phase", ["browser setup", "API authentication", "client validation"])
def test_partial_multi_account_provisioning_tears_down_before_restore(
    request, second_account_fault, gad_dataset, dataset_double, failure_phase,
):
    events, expected_error = second_account_fault
    caught_error = None

    def verify_teardown():
        expected_closures = {
            "browser setup": ["close B browser"],
            "API authentication": ["close B public client", "close B browser"],
            "client validation": ["close B public client", "close B authenticated client", "close B browser"],
        }
        assert [event for event in events if not event.startswith("open ")] == [
            "close A public client", *expected_closures[failure_phase],
            "close A authenticated client", "close A browser", "restore",
        ]
        assert [call.args for call in dataset_double[2].get.call_args_list].count((DEFAULT_RESTORE,)) == 1
        gad_dataset.require_ready()
        assert caught_error is expected_error

    request.addfinalizer(verify_teardown)
    provision = request.getfixturevalue("authenticated_gad_accounts")
    account_a = provision()
    assert account_a.browser.user_id == 101
    with account_a.client.get("/api/login") as account_a_response:
        assert account_a_response.status_code == 200
    assert events == ["open A browser", "open A public client", "close A public client", "open A authenticated client"]
    with pytest.raises(GadError, match=f"synthetic {failure_phase} failure") as caught:
        provision()
    caught_error = caught.value


@pytest.mark.parametrize("failure_phase", ["client validation"])
def test_caught_provisioning_failure_closes_incomplete_account_and_blocks_retry(
    request, second_account_fault, gad_dataset,
):
    events, problem = second_account_fault
    provision = request.getfixturevalue("authenticated_gad_accounts")
    account_a = provision()
    with pytest.raises(GadError) as caught:
        provision()
    assert caught.value is problem
    assert [event for event in events if event.startswith("close ")] == [
        "close A public client", "close B public client",
        "close B authenticated client", "close B browser",
    ]
    assert "restore" not in events
    assert "close A browser" not in events
    with account_a.client.get("/api/login") as account_a_response:
        assert account_a_response.status_code == 200
    with pytest.raises(GadError, match="readiness"):
        gad_dataset.require_ready()
    events_before_retry = events.copy()
    with pytest.raises(GadError, match="earlier failure"):
        provision()
    assert events == events_before_retry


@pytest.mark.parametrize("failure_phase", ["none"])
def test_two_completed_accounts_remain_owned_until_fixture_teardown(
    request, second_account_fault, gad_dataset,
):
    events, _ = second_account_fault

    def verify_teardown():
        assert events[-5:] == [
            "close B authenticated client", "close B browser",
            "close A authenticated client", "close A browser", "restore",
        ]
        gad_dataset.require_ready()

    request.addfinalizer(verify_teardown)
    provision = request.getfixturevalue("authenticated_gad_accounts")
    account_a, account_b = provision(), provision()
    assert (account_a.browser.user_id, account_b.browser.user_id) == (101, 102)
    assert account_a.client is not account_b.client
    assert [event for event in events if event.startswith("close ")] == [
        "close A public client", "close B public client",
    ]


def failure_leaves(error):
    if isinstance(error, BaseExceptionGroup):
        return [leaf for member in error.exceptions for leaf in failure_leaves(member)]
    return [error]


@pytest.mark.parametrize(
    ("primary_fails", "close_fails", "restore_fails"),
    [(False, True, False), (True, True, False), (True, False, True), (True, True, True)],
    ids=["close-only", "primary-and-close", "primary-and-restore", "primary-close-and-restore"],
)
def test_single_account_preserves_failures_after_cleanup_and_restore(
    dataset_double, primary_fails, close_fails, restore_fails,
):
    dataset, environment, http = dataset_double
    dataset.verify()
    events = []
    primary = GadError("synthetic provisioning failure")
    closed = RuntimeError("synthetic account client closure failed")
    public, authenticated = MagicMock(), MagicMock()
    public.__enter__.return_value = public
    public.__exit__.return_value = False
    public.request.side_effect = [
        response(201, {"id": 50}), response(200, {"access_token": "synthetic-account-token"}),
    ]
    authenticated.__enter__.return_value = authenticated
    authenticated.request.side_effect = [
        response(200, {}), response(201, {"id": 6}),
        response(200, {"id": 6, "user_id": 50, "role_id": 2}),
    ]
    if primary_fails:
        authenticated.request.side_effect = primary
    authenticated.get.return_value = response(200, {"id": 6, "user_id": 50})

    def close(*_):
        events.append("close account client")
        if close_fails:
            raise closed

    authenticated.__exit__.side_effect = close
    environment.client.side_effect = [public, authenticated, nullcontext(http), nullcontext(http)]
    dataset_get = http.get.side_effect
    http.get.reset_mock()

    def restore(path):
        if path == DEFAULT_RESTORE:
            events.append("restore")
            if restore_fails:
                raise HttpTransportError("synthetic network failure")
        return dataset_get(path)

    http.get.side_effect = restore
    with pytest.raises((GadError, RuntimeError, ExceptionGroup)) as caught:
        with provision_account(dataset):
            assert not primary_fails

    leaves = failure_leaves(caught.value)
    expected = []
    if primary_fails:
        expected.append(primary)
    if close_fails:
        expected.append(closed)
    if restore_fails:
        assert isinstance(leaves[-1], GadError)
        assert "restore transport failed" in str(leaves[-1])
        expected.append(leaves[-1])
    assert leaves == expected
    assert events == ["close account client", "restore"]
    with pytest.raises(GadError, match="readiness"):
        dataset.require_ready()
    assert [call.args for call in http.get.call_args_list].count((DEFAULT_RESTORE,)) == 1


@pytest.mark.parametrize("failure_phase", ["client validation"])
@pytest.mark.parametrize("second_account_fault", [("B authenticated client", "B browser")], indirect=True)
def test_caught_multi_account_failure_keeps_both_close_errors_and_quarantines_dataset(
    request, second_account_fault, gad_dataset,
):
    events, primary = second_account_fault

    def verify_teardown():
        assert events[-5:] == [
            "close B authenticated client", "close B browser",
            "close A authenticated client", "close A browser", "restore",
        ]
        with pytest.raises(GadError, match="readiness"):
            gad_dataset.require_ready()

    request.addfinalizer(verify_teardown)
    provision = request.getfixturevalue("authenticated_gad_accounts")
    provision()
    with pytest.raises(ExceptionGroup) as caught:
        provision()
    leaves = failure_leaves(caught.value)
    assert leaves[0] is primary
    assert [str(error) for error in leaves[1:]] == [
        "synthetic close of B authenticated client", "synthetic close of B browser",
    ]


def test_successful_restore_consumes_mutation_permission(dataset_double):
    dataset, _, http = dataset_double
    dataset.verify()
    dataset.begin_mutation()
    dataset.restore()
    dataset.require_ready()
    with pytest.raises(GadError, match="restoration|Restoration"):
        dataset.restore()
    assert [call.args for call in http.get.call_args_list].count((DEFAULT_RESTORE,)) == 1


def test_failed_restore_verification_keeps_dataset_unready_after_later_verification(
    dataset_double, fake_clock,
):
    dataset, environment, http = dataset_double
    dataset.verify()
    dataset.begin_mutation()
    environment.database_fingerprint.return_value = "wrong seed"
    with pytest.raises(GadError, match="fingerprint"):
        dataset.restore()
    environment.database_fingerprint.return_value = DEFAULT_FINGERPRINT
    dataset.verify()
    with pytest.raises(GadError, match="readiness"):
        dataset.begin_mutation()
    assert [call.args for call in http.get.call_args_list].count((DEFAULT_RESTORE,)) == 1


@pytest.mark.parametrize("removal_error", [RuntimeError, KeyboardInterrupt])
def test_disposable_gad_preserves_operation_and_unexpected_removal_failure(
    managed_environment, monkeypatch, removal_error,
):
    environment, docker, _ = managed_environment
    original_docker = environment._docker
    primary = GadError("synthetic operation failure")
    secondary = removal_error("synthetic removal failure")

    def fail_removal(*args, **kwargs):
        if args[0] == "rm":
            assert args == ("rm", "--force", CONTAINER_ID)
            assert docker.commands[-1] == ["inspect", "--type", "container", CONTAINER_ID]
            raise secondary
        return original_docker(*args, **kwargs)

    monkeypatch.setattr(environment, "_docker", fail_removal)
    with pytest.raises(BaseExceptionGroup) as caught:
        with environment:
            raise primary
    assert failure_leaves(caught.value) == [primary, secondary]
    if removal_error is KeyboardInterrupt:
        assert not isinstance(caught.value, Exception)


def test_pytest_reports_call_failure_and_combined_teardown_error(tmp_path):
    probe = tmp_path / "test_lifecycle_probe.py"
    probe.write_text(
        """
import pytest
from test_gad_infrastructure import (
    _gad_account_scope, authenticated_gad_accounts, browser, dataset_double,
    gad_browser_context, gad_dataset, gad_environment, second_account_fault,
)
from exercises.api_testing.http_exceptions import HttpTransportError

@pytest.mark.parametrize("failure_phase", ["none"])
@pytest.mark.parametrize("second_account_fault", [("A browser",)], indirect=True)
def test_lifecycle(request, second_account_fault, dataset_double):
    provision = request.getfixturevalue("authenticated_gad_accounts")
    provision()
    provision()
    dataset_double[2].get.side_effect = HttpTransportError("synthetic network failure")
    pytest.fail("synthetic call failure")
""",
        encoding="utf-8",
    )
    tests_directory = Path(__file__).resolve().parent
    environment = {
        name: value for name, value in os.environ.items()
        if not name.upper().startswith(("PYTEST_", "QA_"))
    }
    environment["PYTHONPATH"] = os.pathsep.join(map(str, (tests_directory.parent, tests_directory)))
    environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", probe.name],
        cwd=tmp_path, env=environment, capture_output=True, text=True, timeout=30,
    )

    assert result.returncode == pytest.ExitCode.TESTS_FAILED, result.stdout + result.stderr
    assert "1 failed, 1 error" in result.stdout
    assert "synthetic call failure" in result.stdout
    assert "GAD operation and dataset restoration failed" in result.stdout
    assert "synthetic close of A browser" in result.stdout
    assert "restore transport failed" in result.stdout
