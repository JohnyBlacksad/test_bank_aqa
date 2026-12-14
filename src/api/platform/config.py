from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiSettings(BaseSettings):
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
