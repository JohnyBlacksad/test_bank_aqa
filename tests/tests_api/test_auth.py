import pytest

from api.domain.enums.user_role import UserRole
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.domain.ports.auth_port import AuthPort
from api.platform.config import ApiSettings


class TestAuthorizate:

    @pytest.mark.asyncio
    async def test_admin_authorization_successful(
        self,
        subtests: pytest.Subtests,
        auth_port: AuthPort,
        api_settings: ApiSettings,
    ) -> None:
        payload = AuthUserRequestSchema(
            username=api_settings.backend_admin_username,
            password=api_settings.backend_admin_password.get_secret_value(),
        )

        response = await auth_port.authorization(payload)

        assert response.is_success, f"Ожидался успешный ответ, получено: {response}"

        auth_data = response.unwrap()

        with subtests.test(msg="Проверка наличия токена"):
            assert auth_data.token

        with subtests.test(msg="Проверка соответствия username"):
            assert auth_data.user.username == payload.username

        with subtests.test(msg="Проверка соответствия role"):
            assert auth_data.user.role == UserRole.ADMIN

