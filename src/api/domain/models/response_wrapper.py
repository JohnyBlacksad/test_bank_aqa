from pydantic import JsonValue

from api.domain.framework_error.error import DomainError
from api.domain.models.base_schema import BaseSchema
from api.domain.models.transport_meta import TransportMetadata


class ResponseWrapper[PayloadT](BaseSchema):
    data: PayloadT | None = None
    is_success: bool
    raw_response: JsonValue | None = None
    error_message: str | None = None
    metadata: TransportMetadata
    elapsed_ms: float | None = None


    def unwrap(self) -> PayloadT:
        if not self.is_success or self.data is None:
            raise DomainError(
                "Cannot unwrap failed or empty response",
                operation="ResponseWrapper.unwrap",
                details={
                    "raw_response": self.raw_response, 
                    "metadata": self.metadata.model_dump(mode='json')
                },
            )
        return self.data
