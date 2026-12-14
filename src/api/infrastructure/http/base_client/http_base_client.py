import json

import httpx
from pydantic import (
    JsonValue,
    TypeAdapter,
)

from api.domain.models.base_schema import BaseSchema
from api.domain.models.response_wrapper import ResponseWrapper
from api.domain.models.transport_meta import (
    HeadersBag,
    HttpMetadata,
)
from api.infrastructure.infrastructure_error.errors import ResponseValidationError, TransportConnectionError
from api.infrastructure.tracing.formatter import QueryParams
from api.infrastructure.tracing.tracer import TraceLogger
from api.infrastructure.transport_core.base_transport import BaseTransport


class HttpBaseClient(BaseTransport[httpx.Response]):
    def __init__(self, client: httpx.AsyncClient, tracer: TraceLogger) -> None:
        self._client = client
        self._tracer = tracer
        self._token: str | None = None

    def set_token(self, token: str) -> None:
        self._token = token

    def clear_token(self) -> None:
        self._token = None

    @staticmethod
    def _extract_raw_body(text: str) -> JsonValue:
        if not text:
            return None
        try:
            parsed: JsonValue = json.loads(text)
            return parsed
        except json.JSONDecodeError:
            return text

    async def _send[PayloadT](
        self,
        method: str,
        url: str,
        adapter: TypeAdapter[PayloadT],
        *,
        payload: BaseSchema | None = None,
        params: QueryParams | None = None,
    ) -> ResponseWrapper[PayloadT]:
        trace_id = self._tracer.start_request()
        headers: dict[str, str] = {self._tracer.header_name: trace_id}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"

        json_body = payload.model_dump(mode="json", by_alias=True) if payload else None

        self._tracer.log_request(method=method, url=url, headers=headers, params=params, body=json_body)

        try:
            response = await self._client.request(
                method=method, url=url, json=json_body, params=params, headers=headers
            )
        except httpx.RequestError as exc:
            self._tracer.log_error(method=method, url=url, exc=exc)
            raise TransportConnectionError(
                message=f"HTTP request failed: {exc}",
                operation=f"{method} {url}",
                details={"url": str(exc.request.url) if exc.request else url, "trace_id": trace_id},
            ) from exc

        self._tracer.log_response(
            status=response.status_code,
            elapsed_ms=response.elapsed.total_seconds() * 1000,
            headers=dict(response.headers),
            body=response.text,
        )

        try:
            return await self._wrap_response(response, adapter)
        except ResponseValidationError as exc:
            self._tracer.log_error(method=method, url=url, exc=exc)
            raise

    async def get[PayloadT](
        self, url: str, adapter: TypeAdapter[PayloadT], *, params: QueryParams | None = None
    ) -> ResponseWrapper[PayloadT]:
        return await self._send("GET", url, adapter, params=params)

    async def post[PayloadT](
        self,
        url: str,
        adapter: TypeAdapter[PayloadT],
        *,
        payload: BaseSchema | None = None,
        params: QueryParams | None = None,
    ) -> ResponseWrapper[PayloadT]:
        return await self._send("POST", url, adapter, payload=payload, params=params)

    async def delete[PayloadT](
        self,
        url: str,
        adapter: TypeAdapter[PayloadT],
        *,
        params: QueryParams | None = None,
    ) -> ResponseWrapper[PayloadT]:
        return await self._send("DELETE", url, adapter, params=params)

    async def _wrap_response[PayloadT](
        self,
        raw_response: httpx.Response,
        adapter: TypeAdapter[PayloadT],
    ) -> ResponseWrapper[PayloadT]:

        elapsed_ms = raw_response.elapsed.total_seconds() * 1000

        meta: HttpMetadata = HttpMetadata(
            status_code=raw_response.status_code, headers=HeadersBag.model_validate(dict(raw_response.headers))
        )

        if not raw_response.text.strip():
            return ResponseWrapper(
                data=None,
                is_success=raw_response.is_success,
                raw_response=None,
                error_message=None if raw_response.is_success else f"HTTP {raw_response.status_code}",
                metadata=meta,
                elapsed_ms=elapsed_ms,
            )

        raw_json = self._extract_raw_body(raw_response.text)

        if not raw_response.is_success:
            err_msg = (
                next(
                    (
                        v
                        for k in ("message", "error", "detail")
                        if isinstance(raw_json, dict) and isinstance(v := raw_json.get(k), str)
                    ),
                    None,
                )
                or raw_response.text[:500]
            )

            return ResponseWrapper(
                data=None,
                is_success=False,
                raw_response=raw_json,
                error_message=err_msg,
                metadata=meta,
                elapsed_ms=elapsed_ms,
            )

        data = await self._validate_payload(raw_json, adapter)

        return ResponseWrapper(
            data=data,
            is_success=True,
            raw_response=raw_json,
            metadata=meta,
            elapsed_ms=elapsed_ms,
        )
