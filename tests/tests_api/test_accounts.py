"""Позитивные проверки создания счёта."""

from decimal import Decimal

import allure
import pytest

from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import AccountTransferRequestSchema
from api.domain.models.admin_schema import CreateUserResponseSchema
from api.registries.transaction_types import TransactionType
from tests.assertions.domain.account_assertions import AccountAssertions
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.markers.common_markers import TestMarker
from tests.types import AuthorizedUser, FundedAccounts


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

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @allure.title("Перевод другому пользователю попадает в истории получателя")
    @pytest.mark.asyncio
    async def test_transfer_to_other_user_appears_in_peer_history(
        self,
        funded_accounts: FundedAccounts,
        peer_user: tuple[UserFacade, CreateUserResponseSchema],
        transfer_amount: Decimal,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет внешний перевод и его отражение у получателя.

        Отправитель и получатель разные пользователи. История получателя
        обязана содержать входящий перевод с положительной суммой, а его баланс -
        вырасти на сумму перевода. Знак `amount` подтверждён живым API.
        """
        user_facade, source, _ = funded_accounts
        peer_facade, _ = peer_user

        peer_account = await peer_facade.account_create()

        await user_facade.account_transfer(
            AccountTransferRequestSchema(
                from_account_id=source.id,
                to_account_id=peer_account.id,
                amount=transfer_amount,
            )
        )

        peer_history = await peer_facade.account_transactions(account_id=peer_account.id)

        account_assertions.transactions_match_operations(
            actual=peer_history,
            expected=[(TransactionType.TRANSFER_IN, transfer_amount)],
        )

        account_assertions.primitives.equals(
            msg=f"Peer balance increased by {transfer_amount}",
            actual=peer_history.balance,
            expected=peer_account.balance + transfer_amount,
        )
