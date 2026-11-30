import httpx
from pydantic import BaseModel, ValidationError

from api_layer.domain.exceptions import FrameworkError
from api_layer.domain.results import ActionResult

# TODO вынести кастомные типы в другой слой / реестр

type JsonPrimitive = str | int | float | None
type JsonValue = JsonPrimitive | list[JsonValue] | dict[str, JsonValue]
type JsonObject = dict[str, JsonValue]


# TODO вынести Exceptions в отдельный слой. 
# Внедрять через DI контейнер на те слои, которым это нужно

class TransportError(FrameworkError):
    '''Ошибки сетевого взаимодействия'''


class HttpSession:
    '''Низкоуровневая HTTP-сессия поверх `htppx` с упоковкой ответа в `ActionResult[T]`'''

    def __init__(self, base_url: str, timeout: float = 10.0) -> None:
        # TODO вынести хардкод в конфиг

        self._client = httpx.Client(base_url=base_url, timeout=timeout)

    def set_token(self, token: str) -> None:
        '''Устанавливает Bearer-токен для всех последующих запросов сессии'''
        # TODO вынести хардкод в реестр
        self._client.headers['Authorization'] = f"Bearer {token}"

    def clear_token(self) -> None:
        '''Очищает заголовок авторизации'''
        # TODO вынести хардкод в отдельный реестр
        self._client.headers.pop("Authorization", None)

    def close(self) -> None:
        '''Закрывает сессию'''
        self._client.close()

    def request[T: BaseModel](
            self,
            method: str,
            path: str,
            *,
            json_body: BaseModel | JsonObject | None = None,
            response_model: type[T] | None = None,
        ) -> ActionResult[T]:

        '''Низкоуровневый метод отправки запроса на API'''

        payload: JsonObject | None = None
        if isinstance(json_body, BaseModel):
            payload = json_body.model_dump(mode='json', by_alias=True)
        elif isinstance(json_body, dict):
            payload = json_body

        # TODO вынести все Message в исключениях в слой с иссключениями.

        try:
            response = self._client.request(method=method, url=path, json=payload)
        except httpx.HTTPError as exc:
            raise TransportError(
                f"HTTP request failed:\nMethod={method}\nPath={path}", cause=exc
            ) from exc

        parsed_data: T | None = None

        # TODO вынести все Message в исключениях в слой с иссключениями.

        if response_model is not None and response.is_success and response.text:
            try:
                parsed_data = response_model.model_validate_json(response.text)
            except ValidationError as exc:
                raise TransportError(
                    f"Failed to parse response:\n{response_model.__name__}\nMethod:{method}\nPath:{path}",
                    cause=exc,
                ) from exc

        normalized_headers = {k.lower(): v for k, v in response.headers.items()}

        return ActionResult(
            code=response.status_code,
            metadata=normalized_headers,
            raw_payload=response.text,
            data=parsed_data,
        )