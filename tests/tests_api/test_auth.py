import pytest

from api.domain.models.auth_schema import AuthUserRequestSchema
from api.domain.ports.auth_port import AuthPort
from api.platform.config import ApiSettings


class TestAuthorizate:

    @pytest.mark.asyncio
    async def test_admin_authorization_successful(
            self,
            auth_port: AuthPort,
            api_settings: ApiSettings
        ) -> None:

        payload = AuthUserRequestSchema(
            username=api_settings.backend_admin_username,
            password=api_settings.backend_admin_password.get_secret_value(),
        )

        response = await auth_port.authorization(payload)
        auth_data = response.unwrap()


        assert auth_data.token
