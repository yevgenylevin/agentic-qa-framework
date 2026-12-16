import requests

from exercises.api_testing.http_client import create_local_session


def test_local_sessions_are_independent():
    with create_local_session() as first, create_local_session() as second:
        assert isinstance(first, requests.Session)
        assert isinstance(second, requests.Session)
        assert first is not second
        assert first.trust_env is False
        assert second.trust_env is False

        first.headers["X-Test"] = "first"
        first.cookies.set("synthetic-cookie", "first")

        assert "X-Test" not in second.headers
        assert "synthetic-cookie" not in second.cookies


def test_local_session_ignores_ambient_proxy_configuration(monkeypatch):
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:1")
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:1")
    monkeypatch.setenv("NO_PROXY", "")
    monkeypatch.setenv("REQUESTS_CA_BUNDLE", "synthetic-ca.pem")

    with create_local_session() as session:
        settings = session.merge_environment_settings(
            "https://example.test", {}, None, None, None,
        )

        assert settings["proxies"] == {}
        assert settings["verify"] is True


def test_local_session_preserves_default_redirect_policy():
    with requests.Session() as default, create_local_session() as local:
        assert local.max_redirects == default.max_redirects

        local.max_redirects = 0

        assert default.max_redirects > 0
