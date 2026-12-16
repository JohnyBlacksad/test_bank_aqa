"""Настройки проверки результатов тестов."""

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class VerificationSettings(BaseSettings):
    """Настройки верификации ответов из переменных `VERIFICATION__*` и `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="VERIFICATION__",
        extra="ignore",
    )
