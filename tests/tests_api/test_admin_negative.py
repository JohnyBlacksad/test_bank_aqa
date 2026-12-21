"""Негативные проверки админ-операций."""

import allure
import pytest

from api.application.admin_facade import AdminFacade
from api.domain.models.admin_schema import CreateUserResponseSchema
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.errors.admin import AdminErrors
from tests.registries.markers.common_markers import TestMarker
from tests.types import CreateUserAssertions, UserListAssertions, Violation
from tests.utils.generators.user_generator import UserGenerator


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ADMIN)
@marks(TestMarker.ADMIN, TestMarker.REGRESS, TestMarker.FAST)
class TestNegativeAdmin:
    """Негативные сценарии создания пользователя.

    Некорректные данные собираются через `model_construct`, поэтому проверка
    идёт по ответу банка, а не по падению валидации в тесте.
    """

    @allure.story(AllureStory.USER_CREATION)
    @allure.title("Регистрация с некорректным username отклоняется")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.asyncio
    async def test_invalid_username_rejected(
        self,
        admin_facade: AdminFacade,
        username_violations: list[Violation[str]],
        response_assertions: CreateUserAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        """Проверяет отказ на некорректные имена пользователя.

        Каждый случай выполняется отдельным подтестом.
        """
        for violation in username_violations:
            with subtests.test(msg=f"имя пользователя={violation.value}"):
                wrapper = await admin_facade.create_user(
                    UserGenerator.generate_invalid_user(username=violation.value),
                    strict=False,
                )

                response_assertions(wrapper).has_error(violation.error, message=violation.message)

    @allure.story(AllureStory.USER_CREATION)
    @allure.title("Регистрация с некорректным паролем отклоняется")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.asyncio
    async def test_invalid_password_rejected(
        self,
        admin_facade: AdminFacade,
        password_violations: list[Violation[str]],
        response_assertions: CreateUserAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        """Проверяет отказ на пароли, нарушающие правила сложности.

        Каждый случай выполняется отдельным подтестом.
        """
        for violation in password_violations:
            with subtests.test(msg=f"пароль={violation.value}"):
                wrapper = await admin_facade.create_user(
                    UserGenerator.generate_invalid_user(password=violation.value),
                    strict=False,
                )

                response_assertions(wrapper).has_error(violation.error, message=violation.message)

    @allure.story(AllureStory.ADMIN_ACCESS_CONTROL)
    @allure.title("Список пользователей недоступен обычному пользователю")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_get_users_rejects_user_token(
        self,
        admin_facade_as_user: tuple[AdminFacade, CreateUserResponseSchema],
        response_assertions: UserListAssertions,
    ) -> None:
        """Проверяет что `GET /users` под кредами юзера отклоняется.

        Токен администратора заменен на токен созданного пользователя,
        поэтому вместо списка пользователя должен вернуться отказ.
        """
        (
            facade,
            _,
        ) = admin_facade_as_user
        wrapper = await facade.get_users(strict=False)

        response_assertions(wrapper).has_error(AdminErrors.ADMIN_ACCESS_REQUIRED)
