"""Трассировка запросов к API."""

import contextvars
import logging
import uuid
from collections.abc import Mapping

from api.infrastructure.tracing.formatter import PayloadFormatter, PayloadValue, QueryParams

TRACE_ROOT_LOGGER = "bank"

_trace_id: contextvars.ContextVar[str] = contextvars.ContextVar("trace_id", default="-")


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
            ">>> %s %s trace_id=%s params=%s headers=%s body=%s",
            method,
            url,
            self.current(),
            self._formatter.dump(params),
            self._formatter.dump(headers),
            self._formatter.dump(body),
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
            "<<< %s trace_id=%s elapsed=%.1f ms headers=%s body=%s",
            status,
            self.current(),
            elapsed_ms,
            self._formatter.dump(headers),
            self._formatter.format_body(body),
        )

    def log_error(self, method: str, url: str, exc: Exception) -> None:
        """Логирует ошибку запроса.

        Args:
            method: HTTP-метод запроса.
            url: Путь запроса.
            exc: Исключение, зафиксированное при выполнении запроса.
        """
        self._log.error(
            "!!! %s %s trace_id=%s failed=%s",
            method,
            url,
            self.current(),
            type(exc).__name__,
        )
