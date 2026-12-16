"""Позитивные проверки создания счёта."""

import allure
import pytest

from tests.assertions.domain.account_assertions import AccountAssertions
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.markers.common_markers import TestMarker
from tests.types import AuthorizedUser


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ACCOUNTS)
@marks(TestMarker.ACCOUNTS, TestMarker.REGRESS, TestMarker.FAST)
class TestAccounts:
    """Позитивные сценарии операций со счетами."""

    @allure.story(AllureStory.ACCOUNT_CREATION)
    @allure.title("Создание банковского счёта авторизованным пользователем")
    @pytest.mark.asyncio
    async def test_create_account_successful(
        self,
        authorized_user: AuthorizedUser,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет создание счёта авторизованным пользователем."""
        user_facade, _ = authorized_user
        response = await user_facade.account_create()
        account_assertions.account_created(actual=response)
