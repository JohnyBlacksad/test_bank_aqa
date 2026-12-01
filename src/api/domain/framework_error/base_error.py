import json
from typing import Any


class FrameworkError(Exception):
    def __init__(
            self, 
            message: str,
            *,
            layer: str,
            operation: str | None = None,
            details: dict[str, Any] | None = None,
        )-> None:
        self.message = message
        self.layer = layer
        self.operation = operation
        self.details = details or {}

        op_part = self.operation if self.operation else "NOT_SPECIFIED"
        details_part = str(self.details) if self.details else "EMPTY"
        super().__init__(
            f"\nLAYER=[{self.layer}]"
            f"\nOPERATION=[{op_part}]"
            f"\nMESSAGE={self.message}"
            f"\nDETAILS={details_part}"
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "error_type": type(self).__name__,
            "layer": self.layer,
            "operation": self.operation,
            "message": self.message,
            "details": self.details,
        }

    def to_json(self) -> str:
        return json.dumps(
            self.to_dict(), 
            ensure_ascii=False,
            indent=2, 
            default=str,
        )
