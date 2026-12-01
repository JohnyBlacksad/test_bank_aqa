import json
import sys


class FrameworkError(Exception):
    def __init__(
            self, 
            message: str,
            *,
            layer: str,
            operation: str | None = None,
            details: dict[str, object] | None = None,
            stack_depth: int = 1
        )-> None:
        self.message = message
        self.layer = layer
        self.operation = operation
        self.details = details or {}
        self.stack_depth = stack_depth
        
        frame = sys._getframe(self.stack_depth)
        module = frame.f_globals.get("__name__", "unknown")
        func = frame.f_code.co_name
        line = frame.f_lineno

        self.location = f"{module}.{func}: {line}"

        op_part = self.operation if self.operation else "NOT_SPECIFIED"
        details_part = str(self.details) if self.details else "EMPTY"
        super().__init__(
            f"\nLAYER=[{self.layer}]"
            f"\nLOCATION={self.location}"
            f"\nOPERATION=[{op_part}]"
            f"\nMESSAGE={self.message}"
            f"\nDETAILS={details_part}"
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "error_type": type(self).__name__,
            "layer": self.layer,
            "location": self.location,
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
