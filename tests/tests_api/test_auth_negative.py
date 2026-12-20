"""Негативные проверки аутентификации."""

import allure
import pytest

from api.application.admin_facade import AdminFacade
from api.application.user_facade import UserFacade
from api.domain.models.admin_schema import CreateUserRequestSchema, CreateUserResponseSchema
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
    @allure.severity(allure.severity_level.CRITICAL)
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
    @allure.severity(allure.severity_level.CRITICAL)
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

    @allure.story(AllureStory.LOGIN)
    @allure.title("Вход с пустым логином отклоняется")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.asyncio
    async def test_login_with_empty_username_reject(
        self,
        user_facade: UserFacade,
        wrong_password: str,
        response_assertions: AuthAssertions,
    ) -> None:
        """Проверяет отказ на пустой логин.

        Банк валидирует тело запроса раньше, чем сверяет учетные данные,
        поэтому ответом является ошибка валидации, а не ошибка учетных данных.
        """
        wrapper = await user_facade.authorization(
            AuthUserRequestSchema(
                username="",
                password=wrong_password,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(AuthErrors.USERNAME_REQUIRED)

    @allure.story(AllureStory.LOGIN)
    @allure.title("Вход с пустым паролем отклоняется")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.asyncio
    async def test_login_with_empty_password_reject(
        self,
        registered_user: CreateUserResponseSchema,
        user_facade: UserFacade,
        response_assertions: AuthAssertions,
    ) -> None:
        """Проверяет отказ на пустой пароль при существующим логине."""
        wrapper = await user_facade.authorization(
            AuthUserRequestSchema(
                username=registered_user.username,
                password="",
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(AuthErrors.PASSWORD_REQUIRED)

    @allure.story(AllureStory.LOGIN)
    @allure.title("Вход с логином в другом регистре отклоняется")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.asyncio
    async def test_login_with_other_case_username_reject(
        self,
        admin_facade: AdminFacade,
        user_payload: CreateUserRequestSchema,
        user_facade: UserFacade,
        cleanup_users: list[int],
        response_assertions: AuthAssertions,
    ) -> None:
        """Проверяет, что логин различает регистр символов.

        Логин переводится в верхний регистр при верном пароле.
        Банк отвечает той же ошибкой, что и при полностью неверных данных.
        """
        user = await admin_facade.create_user(request=user_payload)
        cleanup_users.append(user.id)

        wrapper = await user_facade.authorization(
            AuthUserRequestSchema(
                username=user_payload.username.upper(),
                password=user_payload.password,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(AuthErrors.INVALID_CREDENTIALS)

    @allure.story(AllureStory.LOGIN)
    @allure.title("Вход после удаления учетной записи отклоняется")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_login_after_user_deleted_reject(
        self,
        admin_facade: AdminFacade,
        user_facade: UserFacade,
        user_payload: CreateUserRequestSchema,
        cleanup_users: list[int],
        response_assertions: AuthAssertions,
    ) -> None:
        """Проверяет, что удаленный пользователь не может войти.

        Учетная запись удалеятся до попытки входа. Повторный вход отклоняется
        той же ошибкой, что и при неизвестном логине.
        """
        user = await admin_facade.create_user(request=user_payload)
        cleanup_users.append(user.id)

        await admin_facade.delete_user_by_id(user_id=user.id)

        wrapper = await user_facade.authorization(
            AuthUserRequestSchema(
                username=user_payload.username,
                password=user_payload.password,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(AuthErrors.INVALID_CREDENTIALS)
