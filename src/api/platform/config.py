from pydantic import (
    BaseModel, 
    Field, 
    SecretStr
)


class ApiSettings(BaseModel):
    base_url: str
    timeout: float = 10.0
    transport: str = "http"
    backend_admin_username: str
    backend_admin_password: SecretStr


class VerificationSettings(BaseModel):
    poll_timeout_sec: float = Field(gt=0)
    poll_interval_sec: float = Field(gt=0)