"""JSON-in/JSON-out adapter contract."""

from typing import Any, Callable


def validate_payload(payload: dict[str, Any]) -> None:
    if not isinstance(payload, dict):
        raise TypeError("adapter payload must be a JSON object")
    if "params" not in payload:
        raise ValueError("adapter payload requires params")


def validate_result(result: dict[str, Any]) -> None:
    if not isinstance(result, dict):
        raise TypeError("adapter result must be a JSON object")
    if "result" not in result:
        raise ValueError("adapter result requires result")


def adapter_run(
    function: Callable[[dict[str, Any]], dict[str, Any]],
    payload: dict[str, Any],
) -> dict[str, Any]:
    validate_payload(payload)
    result = function(payload)
    validate_result(result)
    return result
