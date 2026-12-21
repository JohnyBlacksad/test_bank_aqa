"""Базовая ошибка слоя инфраструктуры."""

from api.domain.framework_error.base_error import FrameworkError


class InfrastructureError(FrameworkError):
    """Ошибка инфраструктурного слоя с уровнем `INFRASTRUCTURE`."""

    def __init__(
        self,
        message: str,
        *,
        operation: str | None = None,
        details: dict[str, object] | None = None,
        stack_depth: int = 1,
    ) -> None:
        """Передаёт сообщение и контекст в `FrameworkError` с уровнем `INFRASTRUCTURE`.

        Args:
            message: Текст ошибки.
            operation: Название операции, где произошла ошибка.
            details: Дополнительные сведения об ошибке.
            stack_depth: Глубина стека для исключения.
        """
        super().__init__(
            message, layer="INFRASTRUCTURE", operation=operation, details=details, stack_depth=stack_depth + 1
        )
