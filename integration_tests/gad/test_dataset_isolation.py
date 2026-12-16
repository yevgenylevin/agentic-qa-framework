import secrets
from uuid import uuid4

import pytest

from exercises.file_handling.secret_value import SecretValue
from exercises.gad.accounts import authenticate_api
from exercises.gad.dataset import DEFAULT_FINGERPRINT
from exercises.gad.environment import GadError, wait_until


def _user_ids(client, email):
    with client.get(
        "/api/users", params={"email": email.reveal()}
    ) as response:
        if response.status_code == 404:
            return []

        assert response.status_code == 200
        records = response.json()
        assert isinstance(records, list)
        return [user["id"] for user in records]


def _assert_login_status(dataset, authorization, expected):
    with dataset.owned_resource(
        dataset.environment.client(authorization)
    ) as client:
        with client.get("/api/login") as response:
            assert response.status_code == expected


def test_repeated_mutations_restore_dataset_and_invalidate_authentication(
    gad_dataset,
):
    environment = gad_dataset.environment
    previous_email = None

    for _ in range(2):
        gad_dataset.require_ready()
        environment.verify_ownership()

        assert environment.database_fingerprint(
            timeout=5
        ) == DEFAULT_FINGERPRINT

        email = SecretValue(
            f"qa-isolation-{uuid4().hex}@example.invalid"
        )
        password = SecretValue(secrets.token_urlsafe(24))

        if previous_email is not None:
            assert email.reveal() != previous_email.reveal()

        with gad_dataset.mutation():
            with pytest.raises(GadError, match="readiness"):
                gad_dataset.require_ready()

            with gad_dataset.owned_resource(
                environment.client()
            ) as public:
                assert _user_ids(public, email) == []

                if previous_email is not None:
                    assert _user_ids(public, previous_email) == []

                with public.post(
                    "/api/users",
                    json={
                        "firstname": "Synthetic",
                        "lastname": "Isolation",
                        "avatar": "./data/users/qa-probe.png",
                        "email": email.reveal(),
                        "password": password.reveal(),
                    },
                ) as response:
                    assert response.status_code == 201
                    user_id = response.json()["id"]
                    assert type(user_id) is int

                assert _user_ids(public, email) == [user_id]

                authorization = authenticate_api(
                    public, email, password
                )

            _assert_login_status(gad_dataset, authorization, 200)

            wait_until(
                lambda remaining: environment.database_fingerprint(
                    timeout=min(5, remaining)
                ) != DEFAULT_FINGERPRINT,
                30,
                "Synthetic mutation did not change database fingerprint",
            )

        gad_dataset.require_ready()

        assert environment.database_fingerprint(
            timeout=5
        ) == DEFAULT_FINGERPRINT

        with gad_dataset.owned_resource(
            environment.client()
        ) as public:
            assert _user_ids(public, email) == []

        _assert_login_status(gad_dataset, authorization, 401)

        previous_email = email
