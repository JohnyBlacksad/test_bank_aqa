from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class VerificationSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="VERIFICATION__",
        extra="ignore",
    )

    poll_timeout_sec: float = Field(gt=0)
    poll_interval_sec: float = Field(gt=0)
