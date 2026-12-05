import json

import httpx
from pydantic import JsonValue, TypeAdapter

from api.domain.models.base_schema import BaseSchema
from api.domain.models.response_wrapper import ResponseWrapper
from api.infrastructure.infrastructure_error.infra_error import InfrastructureError
from api.infrastructure.transport_core.base_transport import BaseTransport

QueryParams = dict[str, str | int | float | bool]


class HttpBaseClient(BaseTransport[httpx.Response]):
    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client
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

    async def _send[T](
            self,
            method: str,
            url: str,
            adapter: TypeAdapter[T],
            *,
            payload: BaseSchema | None = None,
            params: QueryParams | None = None,
    ) -> ResponseWrapper[T]:
        headers: dict[str, str] = {}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"

        json_body = payload.model_dump(mode="json", by_alias=True) if payload else None

        try:
            response = await self._client.request(
                method=method,
                url=url,
                json=json_body,
                params=params,
                headers=headers,
            )
        except httpx.RequestError as exc:
            raise InfrastructureError(
                message=f"HTTP request failed: {exc}",
                operation=f"{method} {url}",
                details={"url": str(exc.request.url) if exc.request else url},
            ) from exc

        return await self._wrap_response(response, adapter)

    async def get[T](
            self,
            url: str,
            adapter: TypeAdapter[T],
            *,
            params: QueryParams | None = None
        ) -> ResponseWrapper[T]:
        return await self._send("GET", url, adapter, params=params)

    async def post[T](
            self,
            url: str,
            adapter: TypeAdapter[T],
            *,
            payload: BaseSchema | None = None,
            params: QueryParams | None = None,
        ) -> ResponseWrapper[T]:
        return await self._send("POST", url, adapter, payload=payload, params=params)

    async def delete[T](
            self,
            url: str,
            adapter: TypeAdapter[T],
            *,
            params: QueryParams | None = None,
        ) -> ResponseWrapper[T]:
        return await self._send("DELETE", url, adapter, params=params)

    async def _wrap_response[T](
            self,
            raw_response: httpx.Response,
            adapter: TypeAdapter[T],
        ) -> ResponseWrapper[T]:

        elapsed_ms = raw_response.elapsed.total_seconds() * 1000
        
        meta: dict[str, JsonValue] = {
            "status_code": raw_response.status_code,
            "headers": dict(raw_response.headers),
        }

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
                next((v for k in ("message", "error", "detail") 
                            if isinstance(raw_json, dict) and 
                            isinstance(v := raw_json.get(k), str)),
                            None,) or raw_response.text[:500]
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
