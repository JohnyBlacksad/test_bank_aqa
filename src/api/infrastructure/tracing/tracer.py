import contextvars
import logging
import uuid
from collections.abc import Mapping

from api.infrastructure.tracing.formatter import PayloadFormatter, PayloadValue, QueryParams

TRACE_ROOT_LOGGER = "bank"

_trace_id: contextvars.ContextVar[str] = contextvars.ContextVar("trace_id", default="-")


class TraceLogger:
    def __init__(self, header_name: str, level: str, formatter: PayloadFormatter) -> None:
        self._header_name = header_name
        self._formatter = formatter
        self._log = logging.getLogger(f"{TRACE_ROOT_LOGGER}.trace")
        logging.getLogger(TRACE_ROOT_LOGGER).setLevel(level.upper())

    @property
    def header_name(self) -> str:
        return self._header_name

    def current(self) -> str:
        return _trace_id.get()

    def start_request(self) -> str:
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
        self._log.info(
            "<<< %s trace_id=%s elapsed=%.1f ms headers=%s body=%s",
            status,
            self.current(),
            elapsed_ms,
            self._formatter.dump(headers),
            self._formatter.format_body(body),
        )

    def log_error(self, method: str, url: str, exc: Exception) -> None:
        self._log.error(
            "!!! %s %s trace_id=%s failed=%s",
            method,
            url,
            self.current(),
            type(exc).__name__,
        )
