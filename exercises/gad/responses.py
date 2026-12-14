"""Match browser responses to requests made during GAD workflows."""

from urllib.parse import SplitResult, parse_qs, urlsplit

from playwright.sync_api import Response


def matches_get(response: Response, origin: SplitResult, path: str, **query: str) -> bool:
    url = urlsplit(response.request.url)
    params = parse_qs(url.query)
    return (
        response.request.method == "GET"
        and response.status == 200
        and (url.scheme, url.netloc, url.path) == (origin.scheme, origin.netloc, path)
        and all(params.get(name) == [value] for name, value in query.items())
    )
