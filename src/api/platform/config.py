from pydantic import BaseModel, SecretStr


class ApiSettings(BaseModel):
    base_url: str
    timeout: float = 10.0
    transport: str = "http"
    backend_admin_username: str
    backebd_admin_password: SecretStr