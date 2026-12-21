"""Трассировка запросов к API."""

import contextvars
import logging
import uuid
from collections.abc import Mapping

from api.infrastructure.tracing.formatter import PayloadFormatter, PayloadValue, QueryParams

TRACE_ROOT_LOGGER = "bank"

FIELD_INDENT = "    "
"""Отступ полей внутри записи лога."""

_trace_id: contextvars.ContextVar[str] = contextvars.ContextVar("trace_id", default="-")


def _format_record(title: str, fields: Mapping[str, str]) -> str:
    """Собирает многострочную запись лога.

    Заголовок идёт первой строкой, поля — со своим отступом. Многострочные
    значения (отформатированный JSON) выравниваются под именем поля, поэтому
    вложенные структуры читаются как блоки.

    Args:
        title: Первая строка записи.
        fields: Поля записи с уже отформатированными значениями.

    Returns:
        Запись лога в виде многострочного блока.
    """
    lines = [title]
    for label, value in fields.items():
        head, *continuation = value.splitlines() or ["-"]
        lines.append(f"{FIELD_INDENT}{label}: {head}")
        lines.extend(f"{FIELD_INDENT}{part}" for part in continuation)
    return "\n".join(lines)


class TraceLogger:
    """Логгер трассировки запросов с идентификатором в контексте.

    Хранит текущий `trace_id` в `contextvars`, поэтому идентификатор не
    теряется между асинхронными задачами одного теста.
    """

    def __init__(self, header_name: str, level: str, formatter: PayloadFormatter) -> None:
        """Настраивает логгер и уровень логирования.

        Args:
            header_name: Имя заголовка с идентификатором запроса.
            level: Уровень логирования корня `bank`.
            formatter: Форматтер тел для логов.
        """
        self._header_name = header_name
        self._formatter = formatter
        self._log = logging.getLogger(f"{TRACE_ROOT_LOGGER}.trace")
        logging.getLogger(TRACE_ROOT_LOGGER).setLevel(level.upper())

    @property
    def header_name(self) -> str:
        """Имя заголовка с идентификатором запроса."""
        return self._header_name

    def current(self) -> str:
        """Возвращает текущий идентификатор запроса из контекста."""
        return _trace_id.get()

    def start_request(self) -> str:
        """Генерирует новый идентификатор и сохраняет его в контекст.

        Returns:
            Идентификатор запроса в шестнадцатеричном виде.
        """
        trace_id = uuid.uuid4().hex
        _trace_id.set(trace_id)
        return trace_id

    def log_request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        params: QueryParams | None,
        body: PayloadValue | None,
    ) -> None:
        """Логирует исходящий запрос.

        Args:
            method: HTTP-метод запроса.
            url: Путь запроса.
            headers: Заголовки запроса.
            params: Параметры запроса.
            body: Тело запроса.
        """
        self._log.info(
            _format_record(
                f">>> {method} {url}",
                {
                    "trace_id": self.current(),
                    "params": self._formatter.dump(params),
                    "headers": self._formatter.dump(headers),
                    "body": self._formatter.dump(body),
                },
            )
        )

    def log_response(self, status: int, elapsed_ms: float, headers: Mapping[str, str], body: str) -> None:
        """Логирует входящий ответ.

        Args:
            status: HTTP-код ответа.
            elapsed_ms: Время выполнения запроса в миллисекундах.
            headers: Заголовки ответа.
            body: Тело ответа в виде строки.
        """
        self._log.info(
            _format_record(
                f"<<< {status}",
                {
                    "trace_id": self.current(),
                    "elapsed": f"{elapsed_ms:.1f} ms",
                    "headers": self._formatter.dump(headers),
                    "body": self._formatter.format_body(body),
                },
            )
        )

    def log_error(self, method: str, url: str, exc: Exception) -> None:
        """Логирует ошибку запроса.

        Args:
            method: HTTP-метод запроса.
            url: Путь запроса.
            exc: Исключение, зафиксированное при выполнении запроса.
        """
        self._log.error(
            _format_record(
                f"!!! {method} {url}",
                {"trace_id": self.current(), "failed": type(exc).__name__},
            )
        )
