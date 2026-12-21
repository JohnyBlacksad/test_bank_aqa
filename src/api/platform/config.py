"""Конфигурация тестовой платформы API."""

from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiSettings(BaseSettings):
    """Настройки доступа к API, читаемые из `.env`.

    Переменные окружения имеют префикс `API__`, например
    `API__BASE_URL` соответствует полю `base_url`.

    Attributes:
        base_url: Базовый URL API.
        timeout: Таймаут запросов в секундах.
        transport: Тип транспорта для запросов.
        backend_admin_username: Логин администратора бэкенда.
        backend_admin_password: Пароль администратора бэкенда. Значение маскируется
            в логах (`SecretStr`).
        trace_header_name: Имя заголовка с идентификатором запроса.
            По умолчанию `X-Request-Id`.
        log_level: Уровень логирования. По умолчанию `INFO`.
        log_body_limit: Максимальная длина тела ответа для логирования, символы.
            По умолчанию `10000`.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="API__",
        extra="ignore",
    )

    base_url: str
    timeout: float
    transport: str
    backend_admin_username: str
    backend_admin_password: SecretStr
    trace_header_name: str = "X-Request-Id"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_body_limit: int = 10000
