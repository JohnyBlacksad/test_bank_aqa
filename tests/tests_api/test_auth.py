import pytest

from api.application.user_facade import UserFacade
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.platform.config import ApiSettings
from api.registries.user_role_dto import UserRole
from tests.assertions.domain.user_assertions import UserAssertions


@pytest.mark.auth
class TestAuthenticate:
    @pytest.mark.asyncio
    async def test_admin_authorization_successful(
        self,
        user_facade: UserFacade,
        api_settings: ApiSettings,
        user_assertions: UserAssertions,
    ) -> None:

        payload = AuthUserRequestSchema(
            username=api_settings.backend_admin_username,
            password=api_settings.backend_admin_password.get_secret_value(),
        )

        response = await user_facade.authorization(payload)

        user_assertions.auth.authenticated(
            actual=response,
            expected_username=payload.username,
            expected_role=UserRole.ADMIN,
        )
