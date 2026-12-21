"""Ошибки доменного слоя."""

from api.domain.framework_error.base_error import FrameworkError


class DomainError(FrameworkError):
    """Ошибка доменного слоя с фиксированным слоем DOMAIN."""

    def __init__(
        self,
        message: str,
        *,
        operation: str | None = None,
        details: dict[str, object] | None = None,
        stack_depth: int = 1,
    ) -> None:
        """Инициализирует ошибку доменного слоя.

        Args:
            message: Человекочитаемое описание ошибки.
            operation: Имя операции. При отсутствии логируется как NOT_SPECIFIED.
            details: Дополнительные данные. Пустой словарь при отсутствии.
            stack_depth: Глубина кадра стека. Увеличен на 1,
                чтобы указать на вызывающий код.
        """
        super().__init__(message, layer="DOMAIN", operation=operation, details=details, stack_depth=stack_depth + 1)
