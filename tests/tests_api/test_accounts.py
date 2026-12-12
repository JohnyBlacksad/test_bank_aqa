import pytest

from api.application.user_facade import UserFacade
from api.domain.models.admin_schema import CreateUserResponseSchema
from tests.assertions.domain.account_assertions import AccountAssertions


@pytest.mark.accounts
class TestAccounts:
    @pytest.mark.asyncio
    async def test_create_account_successful(
        self,
        authorized_user: tuple[UserFacade, CreateUserResponseSchema],
        account_assertions: AccountAssertions,
    ) -> None:
        user_facade, _ = authorized_user
        response = await user_facade.account_create()
        account_assertions.account_created(actual=response)
