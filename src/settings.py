from pydantic_settings import BaseSettings, SettingsConfigDict

from api.platform.config import ApiSettings, VerificationSettings


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    api: ApiSettings
    verification: VerificationSettings