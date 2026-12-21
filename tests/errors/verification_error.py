"""Ошибка непрошедшей проверки."""

from api.domain.framework_error.base_error import FrameworkError


class VerificationError(FrameworkError):
    """Проверка не прошла."""

    def __init__(
        self,
        message: str,
        *,
        operation: str | None = None,
        details: dict[str, object] | None = None,
        stack_depth: int = 1,
    ) -> None:
        """Инициализирует ошибку слоя `TESTS`.

        Глубина стека увеличивается на единицу, чтобы в трейсе не было кадра
        самого конструктора.

        Args:
            message: Сообщение об ошибке.
            operation: Имя операции, где произошла ошибка.
            details: Дополнительные данные для отчёта.
            stack_depth: Глубина стека до raise, по умолчанию 1.
        """
        super().__init__(
            message,
            layer="TESTS",
            operation=operation,
            details=details,
            stack_depth=stack_depth + 1,
        )
