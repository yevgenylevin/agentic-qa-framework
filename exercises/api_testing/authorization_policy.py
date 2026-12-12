"""Role and ownership permissions for protected training resources."""

from exercises.api_testing.server_authentication import SyntheticIdentity


def can_access_resources(identity: SyntheticIdentity) -> bool:
    return can_delete_resource(identity) or "viewer" in identity.roles


def can_read_resource(identity: SyntheticIdentity, owner_id: int) -> bool:
    return can_delete_resource(identity) or (
        "viewer" in identity.roles and identity.id == owner_id
    )


def can_delete_resource(identity: SyntheticIdentity) -> bool:
    return "admin" in identity.roles
