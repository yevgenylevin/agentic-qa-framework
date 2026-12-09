from typing import Any

import requests


class ResponseProcessingError(Exception):
    pass


class UnexpectedContentTypeError(ResponseProcessingError):
    pass


class InvalidJsonError(ResponseProcessingError):
    pass


def get_media_type(response: requests.Response) -> str:
    content_type = response.headers.get("Content-Type", "")

    return content_type.split(";", 1)[0].strip().lower()


def is_json_media_type(media_type: str) -> bool:
    return (
        media_type == "application/json"
        or (
            media_type.startswith("application/")
            and media_type.endswith("+json")
        )
    )


def parse_json_response(response: requests.Response) -> Any:
    media_type = get_media_type(response)

    if not is_json_media_type(media_type):
        raise UnexpectedContentTypeError(
            f"Expected JSON content type, got "
            f"{media_type or '<missing>'}"
        )

    try:
        return response.json()

    except requests.exceptions.JSONDecodeError as exc:
        raise InvalidJsonError(
            "Response body contains invalid JSON"
        ) from exc