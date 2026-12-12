import pytest

from exercises.api_testing.authorization_policy import (
    can_access_resources,
    can_delete_resource,
    can_read_resource,
)
from exercises.api_testing.server_authentication import SyntheticIdentity


@pytest.mark.parametrize(
    ("roles", "can_enter", "can_read_own", "can_read_foreign", "can_delete"),
    [
        pytest.param(("viewer",), True, True, False, False, id="viewer"),
        pytest.param(("admin",), True, True, True, True, id="admin"),
        pytest.param(("tester",), False, False, False, False, id="unknown"),
        pytest.param(("Admin",), False, False, False, False, id="wrong-case"),
        pytest.param((), False, False, False, False, id="no-role"),
    ],
)
def test_protected_resource_permissions(
    roles, can_enter, can_read_own, can_read_foreign, can_delete
):
    identity = SyntheticIdentity(101, "policy_test_user", roles)

    assert can_access_resources(identity) is can_enter
    assert can_read_resource(identity, 101) is can_read_own
    assert can_read_resource(identity, 303) is can_read_foreign
    assert can_delete_resource(identity) is can_delete
