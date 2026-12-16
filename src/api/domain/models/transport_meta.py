"""Метаданные транспорта: HTTP, gRPC, WebSocket, etc."""

from typing import (
    Annotated,
    Literal,
)

from pydantic import (
    Field,
    model_validator,
)

from api.domain.models.base_schema import BaseSchema


class HeadersBag(BaseSchema):
    """Контейнер заголовков с нормализацией ключей.

    Позволяет передать как словарь `{"items": {...}}`,
    так и плоский словарь без обёртки.

    Attributes:
        items: Заголовки. Ключи приводятся к нижнему регистру.
    """

    items: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def _normalize_keys(cls, data: object) -> object:
        """Классовый метод нормализации ключей.

        Args:
            data: объект с метаданными.

        Returns:
            data: словарь с нормализованными ключами.
        """
        if isinstance(data, dict) and "items" not in data:
            return {"items": {str(k).lower(): str(v) for k, v in data.items()}}
        return data


class HttpMetadata(BaseSchema):
    """Метаданные HTTP ответа.

    Attributes:
        transport: Тип транспорта. Всегда `http`.
        status_code: HTTP-код ответа.
        headers: Заголовки ответа.
    """

    transport: Literal["http"] = "http"
    status_code: int
    headers: HeadersBag = Field(default_factory=HeadersBag)


class GrpcMetadata(BaseSchema):
    """Метаданные gRPC ответа.

    Attributes:
        transport: Тип транспорта. Всегда `grpc`.
        status_code: Числовой код статуса gRPC.
        status_name: Имя статуса gRPC.
        metadata: Заголовки/метаданные ответа.
    """

    transport: Literal["grpc"] = "grpc"
    status_code: int
    status_name: str
    metadata: HeadersBag = Field(default_factory=HeadersBag)


class WsMetadata(BaseSchema):
    """Метаданные WebSocket-сессии.

    Attributes:
        transport: Тип транспорта. Всегда `ws`.
        close_code: Код закрытия соединения. Может быть `None`.
        close_reason: Причина закрытия соединения. Может быть `None`.
        headers: Заголовки рукопожатия.
    """

    transport: Literal["ws"] = "ws"
    close_code: int | None = None
    close_reason: str | None = None
    headers: HeadersBag = Field(default_factory=HeadersBag)


TransportMetadata = Annotated[HttpMetadata | GrpcMetadata | WsMetadata, Field(discriminator="transport")]
"""Совокупность метаданных транспорта, различаемых по полю `transport`."""
