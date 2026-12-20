"""Позитивные проверки админ-операций с пользователями."""

import allure
import pytest

from api.application.admin_facade import AdminFacade
from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import AccountDepositRequestSchema
from api.domain.models.admin_schema import CreateUserRequestSchema, CreateUserResponseSchema
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.registries.user_role_dto import UserRole
from tests.assertions.domain.admin_assertions import AdminAssertions
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.errors.auth import AuthErrors
from tests.registries.limits import BankLimits
from tests.registries.markers.common_markers import TestMarker
from tests.types import AuthAssertions, UserListAssertions
from tests.utils.generators.user_generator import UserGenerator


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ADMIN)
@marks(TestMarker.ADMIN, TestMarker.REGRESS, TestMarker.FAST)
class TestAdmin:
    """Позитивные сценарии админ-эндпоинтов."""

    @allure.story(AllureStory.USER_CREATION)
    @allure.title("Создание пользователя админом")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.asyncio
    async def test_create_user_successful(
        self,
        admin_facade: AdminFacade,
        user_payload: CreateUserRequestSchema,
        cleanup_users: list[int],
        admin_assertions: AdminAssertions,
    ) -> None:
        """Проверяет создание пользователя и совпадение данных с запросом."""
        response = await admin_facade.create_user(request=user_payload)
        cleanup_users.append(response.id)

        admin_assertions.user_created(actual=response, expected_payload=user_payload)

    @allure.story(AllureStory.USER_LISTING)
    @allure.title("Получение списка пользователей")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_get_user_list_successful(
        self,
        admin_facade: AdminFacade,
        create_user_with_list: list[CreateUserResponseSchema],
        admin_assertions: AdminAssertions,
        response_assertions: UserListAssertions,
    ) -> None:
        """Проверяет, что список пользователей содержит созданных.

        Сначала подтверждается успех ответа через обёртку, затем содержимое
        распаковывается и сравнивается с созданными пользователями.
        """
        raw_response = await admin_facade.get_users(strict=False)
        response_assertions(raw_response).is_succeeded()
        admin_assertions.users_list_contains(raw_response.unwrap(), create_user_with_list)

    @allure.story(AllureStory.USER_DELETION)
    @allure.title("Удаление пользователя по ID")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_delete_user_by_id(
        self,
        admin_facade: AdminFacade,
        user_payload: CreateUserRequestSchema,
        cleanup_users: list[int],
        admin_assertions: AdminAssertions,
    ) -> None:
        """Проверяет удаление пользователя по идентификатору."""
        response = await admin_facade.create_user(request=user_payload)
        cleanup_users.append(response.id)

        deleted = await admin_facade.delete_user_by_id(user_id=response.id)
        admin_assertions.user_deleted(response=deleted)

    @allure.story(AllureStory.USER_DELETION)
    @allure.title("Удаление всех пользователей с каскадной очисткой")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.destructive
    @pytest.mark.asyncio
    async def test_delete_all_users(
        self,
        admin_facade: AdminFacade,
        create_user_with_list: list[CreateUserResponseSchema],
        admin_assertions: AdminAssertions,
    ) -> None:
        """Проверяет массовое удаление пользователей с каскадной очисткой.

        После удаления список должен не содержать созданных пользователей, а
        сессия админа пересоздаётся, чтобы остальные тесты не работали со старым
        токеном. Тест помечен `destructive` — он меняет глобальное состояние БД.
        """
        deleted_all = await admin_facade.delete_all_users()
        admin_assertions.users_all_deleted(actual=deleted_all)

        remaining_users = await admin_facade.get_users()
        admin_assertions.users_list_excludes(remaining_users, [user.id for user in create_user_with_list])

        await admin_facade.authorize_admin()

    @allure.story(AllureStory.USER_CREATION)
    @allure.title("Создание пользователя сохраняет запрошенную роль")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "role",
        [UserRole.USER, UserRole.CREDIT_USER],
        ids=["ROLE_USER", "ROLE_CREDIT_SECRET"],
    )
    async def test_create_user_with_role_keeps_role(
        self,
        admin_facade: AdminFacade,
        cleanup_users: list[int],
        role: UserRole,
        admin_assertions: AdminAssertions,
    ) -> None:
        """Проверяет, что роль из запроса возвращается в ответе.

        Роль сравнивается явно именованным шагом, а не только диффом моделей,
        поэтому отчет показывает ожидаемую и фактическую роль отдельно.
        """
        payload = UserGenerator.generate_valid_user(user_role=role)
        response = await admin_facade.create_user(request=payload)
        cleanup_users.append(response.id)

        admin_assertions.user_created(actual=response, expected_payload=payload)
        admin_assertions.primitives.equals(msg=f"Созданная роль == {role.value}", actual=response.role, expected=role)

    @allure.story(AllureStory.USER_DELETION)
    @allure.title("Удаление пользователя делает его учетные данные нерабочими")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_deleted_user_cannot_auth(
        self,
        admin_facade: AdminFacade,
        user_facade: UserFacade,
        user_payload: CreateUserRequestSchema,
        admin_assertions: AdminAssertions,
        response_assertions: AuthAssertions,
        cleanup_users: list[int],
    ) -> None:
        """Проверят, что после удаления пользователя вход под его кредами не возможен."""
        user = await admin_facade.create_user(request=user_payload)
        cleanup_users.append(user.id)
        await user_facade.authorization(
            AuthUserRequestSchema(
                username=user_payload.username,
                password=user_payload.password,
            )
        )

        account = await user_facade.account_create()
        await user_facade.account_deposit(
            AccountDepositRequestSchema(
                account_id=account.id,
                amount=BankLimits.DEPOSIT_AMOUNT.min,
            )
        )

        deleted = await admin_facade.delete_user_by_id(user_id=user.id)
        admin_assertions.user_deleted(response=deleted)

        wrapper = await user_facade.authorization(
            AuthUserRequestSchema(
                username=user_payload.username,
                password=user_payload.password,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(AuthErrors.INVALID_CREDENTIALS)
