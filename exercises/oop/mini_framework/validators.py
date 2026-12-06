import math


class StatusValidator:
    def validate(
        self,
        expected: int,
        actual: int
    ) -> bool:
        self._validate_input(expected)
        self._validate_input(actual)

        return expected == actual

    def _validate_input(self, status: int) -> None:
        if type(status) is not int:
            raise TypeError("Status must be an integer")

        if not 100 <= status <= 599:
            raise ValueError(
                "Status must be between 100 and 599"
            )


class TitleValidator:
    def validate(
        self,
        expected: str,
        actual: str
    ) -> bool:
        if not isinstance(expected, str):
            raise TypeError("Expected title must be a string")

        if not isinstance(actual, str):
            raise TypeError("Actual title must be a string")

        return expected == actual


class PerformanceValidator:
    def validate(
        self,
        maximum: float,
        actual: float
    ) -> bool:
        self._validate_input(maximum)
        self._validate_input(actual)

        return actual <= maximum

    def _validate_input(self, value: float) -> None:
        if type(value) not in (int, float):
            raise TypeError(
                "Response time must be numeric"
            )

        if not math.isfinite(value):
            raise ValueError(
                "Response time must be finite"
            )

        if value < 0:
            raise ValueError(
                "Response time cannot be negative"
            )

if __name__ == "__main__":
    status_validator = StatusValidator()
    title_validator = TitleValidator()
    performance_validator = PerformanceValidator()

    print("--- Status validation ---")

    print(status_validator.validate(200, 200))
    print(status_validator.validate(200, 404))
    print(status_validator.validate(503, 503))

    print("\n--- Title validation ---")

    print(title_validator.validate("Login", "Login"))
    print(title_validator.validate("Login", "Dashboard"))
    print(title_validator.validate("Login", "login"))

    print("\n--- Performance validation ---")

    print(performance_validator.validate(1.0, 0.75))
    print(performance_validator.validate(1.0, 1.0))
    print(performance_validator.validate(1.0, 1.25))
    print(performance_validator.validate(1.0, 0))

    print("\n--- Invalid status validation ---")

    invalid_statuses = [
        99,
        600,
        True,
        "200",
        None
    ]

    for value in invalid_statuses:
        try:
            status_validator.validate(200, value)
        except (TypeError, ValueError) as error:
            print(
                f"Rejected {value!r}: "
                f"{type(error).__name__}"
            )
        else:
            raise AssertionError(
                f"Unexpectedly accepted: {value!r}"
            )

    print("\n--- Invalid performance validation ---")

    invalid_times = [
        -0.1,
        float("inf"),
        float("-inf"),
        float("nan"),
        True,
        "0.75",
        None
    ]

    for value in invalid_times:
        try:
            performance_validator.validate(1.0, value)
        except (TypeError, ValueError) as error:
            print(
                f"Rejected {value!r}: "
                f"{type(error).__name__}"
            )
        else:
            raise AssertionError(
                f"Unexpectedly accepted: {value!r}"
            )

    print("\n--- Invalid title validation ---")

    try:
        title_validator.validate("Login", None)
    except TypeError as error:
        print(f"Rejected invalid title: {error}")
    else:
        raise AssertionError("Invalid title accepted")

    print("\nAll negative validation cases passed")
