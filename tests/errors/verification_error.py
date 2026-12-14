from api.domain.framework_error.base_error import FrameworkError


class VerificationError(FrameworkError):
    """Проверка не прошла"""

    def __init__(
        self,
        message: str,
        *,
        operation: str | None = None,
        details: dict[str, object] | None = None,
        stack_depth: int = 1,
    ) -> None:
        super().__init__(
            message,
            layer="TESTS",
            operation=operation,
            details=details,
            stack_depth=stack_depth + 1,
        )
