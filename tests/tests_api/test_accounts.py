import pytest
import allure

from api.application.user_facade import UserFacade
from api.domain.models.admin_schema import CreateUserResponseSchema
from tests.assertions.domain.account_assertions import AccountAssertions
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ACCOUNTS)
@pytest.mark.regress
@pytest.mark.fast
@pytest.mark.accounts
class TestAccounts:
    @allure.story(AllureStory.ACCOUNT_CREATION)
    @pytest.mark.asyncio
    async def test_create_account_successful(
        self,
        authorized_user: tuple[UserFacade, CreateUserResponseSchema],
        account_assertions: AccountAssertions,
    ) -> None:
        user_facade, _ = authorized_user
        response = await user_facade.account_create()
        account_assertions.account_created(actual=response)
