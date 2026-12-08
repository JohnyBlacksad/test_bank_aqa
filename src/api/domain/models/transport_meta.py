from typing import (
    Annotated, 
    Literal,
)

from pydantic import (
    BaseModel,
    Field,
    model_validator,
)

from api.domain.models.base_schema import BaseSchema


class HeadersBag(BaseSchema):
    items: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def _normalize_keys(cls, data: object) -> object:
        if isinstance(data, dict) and 'items' not in data:
            return {"items": {str(k).lower(): str(v) for k, v in data.items()}}
        return data


class HttpMetadata(BaseSchema):
    transport: Literal['http'] = 'http'
    status_code: int
    headers: HeadersBag = Field(default_factory=HeadersBag)


class GrpcMetadata(BaseSchema):
    transport: Literal['grpc'] = 'grpc'
    status_code: int
    status_name: str
    metadata: HeadersBag = Field(default_factory=HeadersBag)


class WsMetadata(BaseSchema):
    transport: Literal['ws'] = 'ws'
    close_code: int | None = None
    close_reason: str | None = None
    headers: HeadersBag = Field(default_factory=HeadersBag)


TransportMetadata = Annotated[
    HttpMetadata |
    GrpcMetadata |
    WsMetadata,
    Field(discriminator='transport')
]