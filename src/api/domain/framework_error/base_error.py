"""Базовая ошибка фреймворка: слой, место вызова и диагностика."""

import json
import sys


class FrameworkError(Exception):
    """Базовое исключение фреймворка с контекстом слоя и места вызова.

    Attributes:
        message: Человекочитаемое описание ошибки.
        layer: Слой фреймворка, где произошла ошибка.
        operation: Имя выполняемой операции или `None`.
        details: Словарь с дополнительными данными контекста.
        stack_depth: Глубина кадра стека для определения места вызова.
        location: Строка с точкой вызова в формате `module.func: line`.
    """

    def __init__(
        self,
        message: str,
        *,
        layer: str,
        operation: str | None = None,
        details: dict[str, object] | None = None,
        stack_depth: int = 1,
    ) -> None:
        """Инициализирует ошибку и вычисляет место её вызова в стеке.

        Args:
            message: Человекочитаемое описание ошибки.
            layer: Слой фреймворка, где произошла ошибка.
            operation: Имя операции. При отсутствии форматируется как `NOT_SPECIFIED`.
            details: Дополнительные данные. Если передано `None`, инициализируется
                пустым словарем.
            stack_depth: Глубина кадра стека, из которого берется место вызова.
                Значение `1` соответствует кадру вызывающего кода.

        Raises:
            ValueError: Если `stack_depth` превышает текущую глубину стека вызовов.
        """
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
        """Представляет ошибку как словарь для сериализации.

        Returns:
            Словарь с типом ошибки, слоем, местом вызова, операцией,
            сообщением и деталями.
        """
        return {
            "error_type": type(self).__name__,
            "layer": self.layer,
            "location": self.location,
            "operation": self.operation,
            "message": self.message,
            "details": self.details,
        }

    def to_json(self) -> str:
        """Сериализует ошибку в отформатированный JSON.

        Returns:
            JSON-строка с отступом 2, неэкранированным юникодом;
            несериализуемые значения приводятся строкой.
        """
        return json.dumps(
            self.to_dict(),
            ensure_ascii=False,
            indent=2,
            default=str,
        )
