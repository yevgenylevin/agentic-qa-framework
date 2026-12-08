from yaml_strict_parser import (
    ConfigurationError,
    parse_configuration
)


SCENARIOS = [
    ("Valid mapping", "environment: staging", True),
    ("Valid nested mapping", "browser:\n  name: chromium", True),
    ("Empty document", "", False),
    ("Comment-only document", "# Comment", False),
    ("Empty mapping", "{}", False),
    ("Root list", "- chromium\n- firefox", False),
    ("Root string", "staging", False),
    ("Root integer", "123", False),
    ("Root boolean", "true", False),
    (
        "Duplicate root keys",
        "environment: staging\nenvironment: production",
        False
    ),
    (
        "Duplicate nested keys",
        "browser:\n  name: chromium\n  name: firefox",
        False
    ),
    ("Integer key", "123: value", False),
    ("Boolean key", "true: value", False),
    ("Invalid syntax", "browsers: [chromium", False),
    ("Unsupported tag", "value: !unsupported example", False),
    (
        "Invalid business values",
        "environment: unknown\ntimeout: -100",
        True
    )
]


def main() -> int:

    passed = 0
    failed = 0

    print("--- Strict YAML Parser Regression ---")

    for name, content, expected in SCENARIOS:

        try:
            parse_configuration(content)
            actual = True
            details = "Configuration accepted"

        except ConfigurationError as error:
            actual = False
            details = str(error)

        scenario_passed = actual == expected

        if scenario_passed:
            passed += 1
            verdict = "PASSED"
        else:
            failed += 1
            verdict = "FAILED"

        print(f"\n{name}: {verdict}")
        print(f"Expected acceptance: {expected}")
        print(f"Actual acceptance: {actual}")
        print(f"Details: {details}")

    print("\n--- Regression Summary ---")
    print(f"Total: {len(SCENARIOS)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())