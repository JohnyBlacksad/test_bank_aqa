from decimal import Decimal

import allure
import pytest

from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    AccountTransferRequestSchema,
    CreateAccountResponseSchema,
)
from api.registries.transaction_types import TransactionType
from tests.assertions.domain.account_assertions import AccountAssertions
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite

AuthorizedAccount = tuple[UserFacade, CreateAccountResponseSchema]
FundedAccounts = tuple[UserFacade, CreateAccountResponseSchema, CreateAccountResponseSchema]


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ACCOUNTS)
@pytest.mark.smoke
@pytest.mark.regress
@pytest.mark.fast
@pytest.mark.accounts
class TestAccountsSmoke:
    @allure.story(AllureStory.ACCOUNT_DEPOSIT)
    @pytest.mark.asyncio
    async def test_deposit_reflected_in_balance(
        self,
        authorized_account: AuthorizedAccount,
        deposit_amount: Decimal,
        account_assertions: AccountAssertions,
    ) -> None:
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
            previos_balance=account.balance,
        )

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @pytest.mark.asyncio
    async def test_transfer_moves_funds_between_accounts(
        self,
        funded_accounts: FundedAccounts,
        deposit_amount: Decimal,
        transfer_amount: Decimal,
        account_assertions: AccountAssertions,
    ) -> None:
        user_facade, source, target = funded_accounts

        transfered = await user_facade.account_transfer(
            AccountTransferRequestSchema(
                from_account_id=source.id,
                to_account_id=target.id,
                amount=transfer_amount,
            )
        )

        account_assertions.transfer_applied(
            actual=transfered,
            expected_from_id=source.id,
            expected_to_id=target.id,
            amount=transfer_amount,
            previous_from_balace=deposit_amount,
        )

    @allure.story(AllureStory.TRANSACTION_HISTORY)
    @pytest.mark.asyncio
    async def test_transaction_history_matches_operation(
        self,
        funded_accounts: FundedAccounts,
        deposit_amount: Decimal,
        transfer_amount: Decimal,
        account_assertions: AccountAssertions,
    ) -> None:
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
