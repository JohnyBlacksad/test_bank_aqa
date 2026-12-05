from abc import ABC, abstractmethod

from pydantic import TypeAdapter, ValidationError

from api.domain.models.response_wrapper import ResponseWrapper
from api.infrastructure.infrastructure_error.infra_error import InfrastructureError


class BaseTransport[RawResponseT](ABC):

    async def _validate_payload[T](
          self,
          raw_payload: str | bytes | object,
          adapter: TypeAdapter[T],
    ) -> T:
        try:
            if isinstance(raw_payload, str | bytes):
                return adapter.validate_json(raw_payload)
            return adapter.validate_python(raw_payload)
        except ValidationError as exc:
            raise InfrastructureError(
                message='Response payload validation failed',
                operation="response validate payload",
                details={"errors": exc.errors(), 'raw_payload': str(raw_payload)[:1000]},
            ) from exc

    @abstractmethod
    async def _wrap_response[T](
        self,
        raw_response: RawResponseT,
        adapter: TypeAdapter[T],

        ) -> ResponseWrapper[T]:

        '''Конвертирует сырой ответ любого транспорта в единый ResponseWrapper'''

