"""Позитивные проверки аутентификации."""

import allure
import pytest

from api.application.admin_facade import AdminFacade
from api.application.user_facade import UserFacade
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.platform.config import ApiSettings
from api.registries.user_role_dto import UserRole
from tests.assertions.domain.user_assertions import UserAssertions
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.markers.common_markers import TestMarker
from tests.utils.generators.user_generator import UserGenerator


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.AUTH)
@marks(TestMarker.AUTH, TestMarker.REGRESS, TestMarker.FAST)
class TestAuthenticate:
    """Позитивные сценарии входа."""

    @allure.story(AllureStory.LOGIN)
    @allure.title("Авторизация администратора")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.asyncio
    async def test_admin_authorization_successful(
        self,
        user_facade: UserFacade,
        api_settings: ApiSettings,
        user_assertions: UserAssertions,
    ) -> None:
        """Проверяет вход администратора с учётными данными из настроек.

        Роль в ответе ожидается `ADMIN`; пароль берётся из секретного поля
        настроек API.
        """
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

    @allure.story(AllureStory.LOGIN)
    @allure.title("Авторизация пользователя возвращает его роль")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "role",
        [UserRole.USER, UserRole.CREDIT_USER, UserRole.ADMIN],
        ids=["ROLE_USER", "ROLE_CREDIT_SECRET", "ROLE_ADMIN"],
    )
    async def test_authorization_returns_user_role(
        self,
        admin_facade: AdminFacade,
        user_facade: UserFacade,
        cleanup_users: list[int],
        role: UserRole,
        user_assertions: UserAssertions,
    ) -> None:
        """Проверяет вход и роль в ответе для не-админских ролей.

        Ответ авторизации проверяется явно: роль, переданная при создании
        пользователя, должна вернуться при его авторизации.
        """
        payload = UserGenerator.generate_valid_user(user_role=role)
        user = await admin_facade.create_user(request=payload)
        cleanup_users.append(user.id)

        response = await user_facade.authorization(
            AuthUserRequestSchema(
                username=payload.username,
                password=payload.password,
            )
        )

        user_assertions.auth.authenticated(
            actual=response,
            expected_username=payload.username,
            expected_role=role,
        )
