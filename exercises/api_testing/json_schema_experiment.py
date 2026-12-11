
from jsonschema import Draft202012Validator

ITEM_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "id": {
            "type": "integer",
            "minimum": 1,
        },
        "name": {
            "type": "string",
            "minLength": 1,
        },
        "quantity": {
            "type": "integer",
            "minimum": 0,
        },
        "status": {
            "type": "string",
            "minLength": 1,
        },
    },
    "required": [
        "id",
        "name",
        "quantity",
        "status",
    ],
    "additionalProperties": False,
}


def main() -> None:
    Draft202012Validator.check_schema(ITEM_SCHEMA)

    validator = Draft202012Validator(ITEM_SCHEMA)

    valid_item = {
        "id": 1,
        "name": "Keyboard",
        "quantity": 5,
        "status": "active",
    }

    scenarios = {
        "Valid item": valid_item,
        "Invalid ID type": {
            **valid_item,
            "id": "1",
        },
        "Negative quantity": {
            **valid_item,
            "quantity": -5,
        },
        "Missing required field": {
            key: value
            for key, value in valid_item.items()
            if key != "name"
        },
        "Unexpected field": {
            **valid_item,
            "price": 100,
        },
        "Multiple violations": {
            **valid_item,
            "id": "1",
            "quantity": -5,
            "name": "",
        },
    }

    for name, payload in scenarios.items():
        print(f"\nScenario: {name}")

        errors = list(validator.iter_errors(payload))

        if not errors:
            print("VALID")
            continue

        print(f"INVALID: {len(errors)} violation(s)")

        for error in errors:
            path = ".".join(map(str, error.absolute_path))
            print(f"  {path or '$'}: {error.message}")


if __name__ == "__main__":
    main()
