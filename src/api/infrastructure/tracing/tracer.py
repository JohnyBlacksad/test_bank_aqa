import contextvars
import logging
import uuid

_trace_id: contextvars.ContextVar[str] = contextvars.ContextVar("trace_id", default="-")


class TraceLogger:
    def __init__(self, header_name: str) -> None:
        self._header_name = header_name
        self._log = logging.getLogger("bank.trace")

    @property
    def header_name(self) -> str:
        return self._header_name

    def current(self) -> str:
        return _trace_id.get()

    def start_request(self) -> str:
        trace_id = uuid.uuid4().hex
        _trace_id.set(trace_id)
        return trace_id

    def log(
        self,
        method: str,
        path: str,
        status: int,
        elapsed_ms: float,
    ) -> None:
        self._log.info(
            "%s %s -> %s (%.1f ms) trace_id=%s",
            method,
            path,
            status,
            elapsed_ms,
            self.current(),
        )
