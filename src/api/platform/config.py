from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiSettings(BaseModel):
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