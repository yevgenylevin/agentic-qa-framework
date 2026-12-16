"""Match browser responses to requests made during GAD workflows."""

from collections.abc import Callable
from urllib.parse import SplitResult, parse_qs, urlsplit

from playwright.sync_api import Page, Response


def matches_get(response: Response, origin: SplitResult, path: str, **query: str) -> bool:
    url = urlsplit(response.request.url)
    params = parse_qs(url.query)
    return (
        response.request.method == "GET"
        and response.status == 200
        and (url.scheme, url.netloc, url.path) == (origin.scheme, origin.netloc, path)
        and all(params.get(name) == [value] for name, value in query.items())
    )


def expect_get_response(
    page: Page,
    origin: SplitResult,
    path: str,
    action: Callable[[], object],
    **query: str,
) -> Response:
    """Register a matching GET response before invoking a caller-owned action."""
    with page.expect_response(
        lambda response: matches_get(response, origin, path, **query)
    ) as result:
        action()
    return result.value
