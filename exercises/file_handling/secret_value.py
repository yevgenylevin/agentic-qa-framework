class SecretValue:

    __slots__ = ("_value",)

    def __init__(self, value: str) -> None:

        if not isinstance(value, str):
            raise TypeError(
                "Secret value must be a string"
            )

        if not value.strip():
            raise ValueError(
                "Secret value cannot be blank"
            )

        self._value = value

    def reveal(self) -> str:
        return self._value

    def __str__(self) -> str:
        return "[REDACTED]"

    def __repr__(self) -> str:
        return "SecretValue([REDACTED])"