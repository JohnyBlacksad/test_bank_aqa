import pytest

from api.application.user_facade import UserFacade
from api.registries.user_role_dto import UserRole
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.platform.config import ApiSettings


class TestAuthenticate:

    @pytest.mark.asyncio
    async def test_admin_authorization_successful(
        self,
        subtests: pytest.Subtests,
        user_facade: UserFacade,
        api_settings: ApiSettings,
    ) -> None:
        payload = AuthUserRequestSchema(
            username=api_settings.backend_admin_username,
            password=api_settings.backend_admin_password.get_secret_value(),
        )

        response = await user_facade.authorization(payload)

        with subtests.test(msg="Проверка наличия токена"):
            assert response.token

        with subtests.test(msg="Проверка соответствия username"):
            assert response.user.username == payload.username

        with subtests.test(msg="Проверка соответствия role"):
            assert response.user.role == UserRole.ADMIN

