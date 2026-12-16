"""Универсальная обертка транспорта над ответом API."""

from pydantic import JsonValue

from api.domain.framework_error.error import DomainError
from api.domain.models.base_schema import BaseSchema
from api.domain.models.transport_meta import TransportMetadata


class ResponseWrapper[PayloadT](BaseSchema):
    """Обертка ответа транспорта с полезной нагрузкой и метаданными.

    Хранит как успешные данные, так и признак ошибки с сообщением,
    а также метаданные транспорта и время выполнения запроса.

    Attributes:
        data: Десериализованная полезная нагрузка (дженерик).
            Принимает `None`, если ответ не содержит тела или завершился ошибкой.
        is_success: Флаг успешности выполнения запроса.
        raw_response: Сырой ответ сервера в JSON-представлении.
        error_message: Текст ошибки при неуспешном запросе.
            Для успешных ответов всегда `None`.
        metadata: Транспортные метаданные ответа (статус-код, заголовки и т.д.).
        elapsed_ms: Время выполнения запроса в миллисекундах.
    """

    data: PayloadT | None = None
    is_success: bool
    raw_response: JsonValue | None = None
    error_message: str | None = None
    metadata: TransportMetadata
    elapsed_ms: float | None = None

    def unwrap(self) -> PayloadT:
        """Извлекает полезную нагрузку ответа.

        Returns:
            Полезная нагрузка при успешном непустом ответе.

        Raises:
            DomainError: Если ответ неуспешен или полезная нагрузка отсутствует.
                В детали попадают исходный ответ и метаданные транспорта.
        """
        if not self.is_success or self.data is None:
            raise DomainError(
                "Cannot unwrap failed or empty response",
                operation="ResponseWrapper.unwrap",
                details={"raw_response": self.raw_response, "metadata": self.metadata.model_dump(mode="json")},
            )
        return self.data
