from requests.exceptions import InvalidHeader
from requests.utils import check_header_validity


def main() -> None:

    scenarios = [
        ("Valid header", "Accept", "application/json"),
        ("Integer value", "X-Test", 123),
        ("Boolean value", "X-Test", True),
        ("Empty name", "", "test"),
        ("Empty value", "X-Test", ""),
        ("None value", "X-Test", None),
        ("Leading whitespace", " X-Test", "value"),
        ("Space inside name", "X Test", "value"),
        ("Colon inside name", "X:Test", "value"),
        ("Newline in value", "X-Test", "hello\nworld"),
        ("CRLF injection", "X-Test", "hello\r\nX-Injected: true"),
        ("Bytes value", "X-Test", b"value"),
        ("Unicode value", "X-Test", "שלום"),
    ]

    for description, name, value in scenarios:

        try:
            check_header_validity((name, value))

        except InvalidHeader as error:
            print(f"{description}: REJECTED")
            print(f"  Reason: {error}")

        else:
            print(f"{description}: ACCEPTED")


if __name__ == "__main__":
    main()