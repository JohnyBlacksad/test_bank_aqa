"""Негативные проверки аутентификации."""

import allure
import pytest

from api.application.user_facade import UserFacade
from api.domain.models.admin_schema import CreateUserResponseSchema
from api.domain.models.auth_schema import AuthUserRequestSchema
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.errors.auth import AuthErrors
from tests.registries.markers.common_markers import TestMarker
from tests.types import AuthAssertions
from tests.utils.generators.user_generator import UserGenerator


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.AUTH)
@marks(TestMarker.AUTH, TestMarker.REGRESS, TestMarker.FAST)
class TestNegativeAuth:
    """Негативные сценарии входа."""

    @allure.story(AllureStory.LOGIN)
    @allure.title("Вход с неверным паролем отклоняется")
    @pytest.mark.asyncio
    async def test_login_with_invalid_password_reject(
        self,
        registered_user: CreateUserResponseSchema,
        user_facade: UserFacade,
        wrong_password: str,
        response_assertions: AuthAssertions,
    ) -> None:
        """Проверяет отказ на валидный по формату, но чужой пароль."""
        wrapper = await user_facade.authorization(
            AuthUserRequestSchema(
                username=registered_user.username,
                password=wrong_password,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(AuthErrors.INVALID_CREDENTIALS)

    @allure.story(AllureStory.LOGIN)
    @allure.title("Вход под несуществующим логином отклоняется")
    @pytest.mark.asyncio
    async def test_login_with_unknown_username_reject(
        self,
        user_facade: UserFacade,
        wrong_password: str,
        response_assertions: AuthAssertions,
    ) -> None:
        """Проверяет отказ на логин, которого нет в системе.

        Банк не раскрывает существование учётной записи: ответ совпадает
        с ошибкой неверного пароля.
        """
        wrapper = await user_facade.authorization(
            AuthUserRequestSchema(
                username=UserGenerator.generate_valid_username(),
                password=wrong_password,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(AuthErrors.INVALID_CREDENTIALS)
