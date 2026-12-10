import requests

from requests.exceptions import (
    RequestException,
    ConnectionError,
    ConnectTimeout,
    ReadTimeout,
    Timeout,
    SSLError,
    HTTPError,
)

def main() -> None:

    exception_types = (
        RequestException,
        ConnectionError,
        ConnectTimeout,
        ReadTimeout,
        Timeout,
        SSLError,
        HTTPError,
    )

    for exception_type in exception_types:

        print(f"\n{exception_type.__name__}")

        for parent in exception_type.__mro__:
            print(f"  {parent.__module__}.{parent.__name__}")

    inheritance_scenarios = (
        (ConnectTimeout, ConnectionError, True),
        (ConnectTimeout, Timeout, True),
        (ReadTimeout, Timeout, True),
        (ReadTimeout, ConnectionError, False),
        (SSLError, ConnectionError, True),
        (HTTPError, RequestException, True),
        (HTTPError, ConnectionError, False),
        (ConnectionError, RequestException, True),
        (Timeout, RequestException, True),
        (ConnectTimeout, HTTPError, False),
    )
    failures = []

    for child, parent, expected in inheritance_scenarios:
        actual = issubclass(child, parent)
        verdict = "PASS" if actual == expected else "FAIL"
        print(
            f"{child.__name__} < {parent.__name__}: "
            f"expected {expected}, actual {actual} - {verdict}"
        )
        if actual != expected:
            failures.append((child.__name__, parent.__name__, expected, actual))

    print(
        f"\nInheritance scenarios: "
        f"{len(inheritance_scenarios) - len(failures)}/"
        f"{len(inheritance_scenarios)} passed"
    )
    if failures:
        raise AssertionError(f"Inheritance relationships differed: {failures}")


if __name__ == "__main__":
    main()