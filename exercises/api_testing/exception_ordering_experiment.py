from requests.exceptions import (
    RequestException,
    ConnectionError,
    ConnectTimeout,
    ReadTimeout,
    Timeout,
    SSLError,
    HTTPError,
)

def classify_general_first(error: RequestException) -> str:

    try:
        raise error

    except ConnectionError:
        return "connection"

    except Timeout:
        return "timeout"

    except ConnectTimeout:
        return "connect_timeout"

    except ReadTimeout:
        return "read_timeout"

    except SSLError:
        return "ssl"

    except RequestException:
        return "request"


def classify_specific_first(error: RequestException) -> str:

    try:
        raise error

    except ConnectTimeout:
        return "connect_timeout"

    except ReadTimeout:
        return "read_timeout"

    except SSLError:
        return "ssl"

    except ConnectionError:
        return "connection"

    except Timeout:
        return "timeout"

    except RequestException:
        return "request"


def main() -> None:
    scenarios = (
        (ConnectTimeout, "connection", "connect_timeout"),
        (ReadTimeout, "timeout", "read_timeout"),
        (SSLError, "connection", "ssl"),
        (ConnectionError, "connection", "connection"),
        (Timeout, "timeout", "timeout"),
        (HTTPError, "request", "request"),
    )
    failures = []
    checks = 0

    for exception_type, general_expected, specific_expected in scenarios:
        general_actual = classify_general_first(exception_type())
        specific_actual = classify_specific_first(exception_type())

        for classifier_name, expected, actual in (
            ("general-first", general_expected, general_actual),
            ("specific-first", specific_expected, specific_actual),
        ):
            checks += 1
            passed = actual == expected
            verdict = "PASS" if passed else "FAIL"
            print(
                f"{exception_type.__name__} ({classifier_name}): "
                f"expected {expected}, actual {actual} - {verdict}"
            )
            if not passed:
                failures.append(
                    f"{exception_type.__name__} ({classifier_name}): "
                    f"expected {expected}, got {actual}"
                )

    print(f"\nClassification checks: {checks - len(failures)}/{checks} passed")
    if failures:
        raise AssertionError("Unexpected classifications: " + "; ".join(failures))


if __name__ == "__main__":
    main()