"""Сквозные проверки операций со счетами."""

from decimal import Decimal

import allure
import pytest

from api.domain.models.accounts_schema import AccountDepositRequestSchema, AccountTransferRequestSchema
from api.registries.transaction_types import TransactionType
from tests.assertions.domain.account_assertions import AccountAssertions
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.markers.common_markers import TestMarker
from tests.types import AuthorizedAccount, FundedAccounts


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ACCOUNTS)
@marks(TestMarker.ACCOUNTS, TestMarker.SMOKE, TestMarker.REGRESS, TestMarker.FAST)
class TestAccountsSmoke:
    """Базовые позитивные сценарии счетов."""

    @allure.story(AllureStory.ACCOUNT_DEPOSIT)
    @allure.title("Пополнение отражается на балансе счёта")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_deposit_reflected_in_balance(
        self,
        authorized_account: AuthorizedAccount,
        deposit_amount: Decimal,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет, что пополнение увеличивает баланс счёта."""
        user_facade, account = authorized_account
        deposited = await user_facade.account_deposit(
            AccountDepositRequestSchema(
                account_id=account.id,
                amount=deposit_amount,
            )
        )
        account_assertions.deposit_applied(
            actual=deposited,
            deposited_amount=deposit_amount,
            previous_balance=account.balance,
        )

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @allure.title("Перевод перемещает средства между счетами")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_transfer_moves_funds_between_accounts(
        self,
        funded_accounts: FundedAccounts,
        deposit_amount: Decimal,
        transfer_amount: Decimal,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет списание с источника и зачисление на приёмник."""
        user_facade, source, target = funded_accounts

        transferred = await user_facade.account_transfer(
            AccountTransferRequestSchema(
                from_account_id=source.id,
                to_account_id=target.id,
                amount=transfer_amount,
            )
        )

        account_assertions.transfer_applied(
            actual=transferred,
            expected_from_id=source.id,
            expected_to_id=target.id,
            amount=transfer_amount,
            previous_from_balance=deposit_amount,
        )

    @allure.story(AllureStory.TRANSACTION_HISTORY)
    @allure.title("История транзакций соответствует выполненной операции")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_transaction_history_matches_operation(
        self,
        funded_accounts: FundedAccounts,
        deposit_amount: Decimal,
        transfer_amount: Decimal,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет, что история содержит пополнение и исходящий перевод.

        Сумма перевода ожидается отрицательной как `TRANSFER_OUT`, поэтому
        проверка различает направление операций.
        """
        user_facade, source, target = funded_accounts

        await user_facade.account_transfer(
            AccountTransferRequestSchema(
                from_account_id=source.id,
                to_account_id=target.id,
                amount=transfer_amount,
            )
        )

        history = await user_facade.account_transactions(account_id=source.id)
        account_assertions.transactions_match_operations(
            actual=history,
            expected=[
                (TransactionType.DEPOSIT, deposit_amount),
                (TransactionType.TRANSFER_OUT, -transfer_amount),
            ],
        )
