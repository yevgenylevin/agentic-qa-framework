"""Check the pinned default seed and serialize mutations and restoration."""

from collections.abc import Iterator
from contextlib import AbstractContextManager, ExitStack, contextmanager

from exercises.api_testing.http_exceptions import HttpTransportError
from exercises.gad.environment import DisposableGad, GadError, finish_gad_operation, wait_until


DEFAULT_FINGERPRINT = "b4feb5cad6f23c3c6230715468641f660b97799eeaf624c8f3970a1b33a5a336"
DEFAULT_RESTORE = "/api/restoreDB"
_ALLOWED_RESTORES = frozenset({DEFAULT_RESTORE})
_REFERENCES = {
    "/api/book-authors": (58, None),
    "/api/book-genres": (45, None),
    "/api/book-shop-roles": (5, {1, 2, 4, 8, 16}),
    "/api/book-shop-order-statuses": (7, {1, 5, 10, 20, 30, 40, 99}),
}


class DefaultDataset:
    def __init__(self, environment: DisposableGad) -> None:
        self.environment = environment
        self._ready = False
        self._may_restore = False
        self._quarantined = False

    def require_ready(self) -> None:
        if not self._ready:
            raise GadError("GAD default dataset readiness has not been established")

    def verify(self) -> None:
        if self._may_restore:
            raise GadError("Cannot verify GAD readiness during an active mutation")
        self._ready = False
        self.environment.verify_ownership()

        def matches_default(remaining: float) -> bool:
            return self.environment.database_fingerprint(min(5, remaining)) == DEFAULT_FINGERPRINT

        wait_until(matches_default, 30, "GAD default database fingerprint did not settle")
        with self.owned_resource(self.environment.client()) as client:
            for path, (count, ids) in _REFERENCES.items():
                try:
                    with client.get(path) as response:
                        rows = response.json() if response.status_code == 200 else None
                    valid = isinstance(rows, list) and len(rows) == count and all(
                        isinstance(row, dict) and type(row.get("id")) is int for row in rows
                    )
                    if valid and (ids is None or {row["id"] for row in rows} == ids):
                        continue
                except (HttpTransportError, ValueError):
                    pass
                raise GadError(f"GAD required reference data failed validation for {path}")
        self._ready = not self._quarantined

    def _quarantine(self) -> None:
        self._quarantined = True
        self._ready = False

    @contextmanager
    def owned_resource[Resource](self, resource: AbstractContextManager[Resource]) -> Iterator[Resource]:
        """Own a GAD browser context or client and quarantine on a failed close."""
        resources = ExitStack()
        acquired = resources.enter_context(resource)

        def close() -> None:
            try:
                resources.close()
            except BaseException:
                self._quarantine()
                raise

        with finish_gad_operation(close, "GAD operation and resource closure failed"):
            yield acquired

    @contextmanager
    def mutation(self) -> Iterator[None]:
        self.begin_mutation()
        with finish_gad_operation(self.restore, "GAD operation and dataset restoration failed"):
            yield

    def begin_mutation(self) -> None:
        self.require_ready()
        self._ready = self._may_restore = False
        self.environment.verify_ownership()
        self._may_restore = True

    def restore(self, path: str = DEFAULT_RESTORE) -> None:
        """Restore the main database once. Module-local databases are separate."""
        if path not in _ALLOWED_RESTORES:
            raise GadError("GAD restoration endpoint is outside the approved allowlist")
        if not self._may_restore:
            raise GadError("Restoration requires a previously verified disposable dataset")
        self._ready = self._may_restore = False
        try:
            self.environment.verify_ownership()
            with self.owned_resource(self.environment.client()) as client:
                try:
                    with client.get(path) as response:
                        status = response.status_code
                except HttpTransportError:
                    raise GadError("GAD restore transport failed; verify state before any further action") from None
            if status != 201:
                raise GadError(f"GAD restore returned HTTP {status}, expected 201")
            self.verify()
        except BaseException:
            self._quarantine()
            raise
