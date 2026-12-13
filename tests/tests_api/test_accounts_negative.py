from collections.abc import Callable
from decimal import Decimal
from http import HTTPStatus

import allure
import pytest

from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    AccountDepositResponseSchema,
    AccountTransferRequestSchema,
    AccountTransferResponseSchema,
    CreateAccountResponseSchema,
)
from api.domain.models.admin_schema import CreateUserResponseSchema
from api.domain.models.response_wrapper import ResponseWrapper
from tests.assertions.transport.response import ResponseAssertions
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.business_rules import BackendErrorTemplate

AuthorizedAccount = tuple[
    UserFacade,
    CreateAccountResponseSchema,
]
FundedAccounts = tuple[
    UserFacade,
    CreateAccountResponseSchema,
    CreateAccountResponseSchema,
]
DepositAssertions = Callable[
    [ResponseWrapper[AccountDepositResponseSchema]],
    ResponseAssertions[AccountDepositResponseSchema],
]
TransferAssertions = Callable[
    [ResponseWrapper[AccountTransferResponseSchema]],
    ResponseAssertions[AccountTransferResponseSchema],
]
CreateAccountAssertions = Callable[
    [ResponseWrapper[CreateAccountResponseSchema]],
    ResponseAssertions[CreateAccountResponseSchema],
]


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ACCOUNTS)
@pytest.mark.regress
@pytest.mark.fast
@pytest.mark.accounts
class TestNegativeAccounts:
    @allure.story(AllureStory.ACCOUNT_CREATION)
    @pytest.mark.asyncio
    async def test_third_account_rejected(
        self,
        authorized_user: tuple[UserFacade, CreateUserResponseSchema],
        response_assertions: CreateAccountAssertions,
    ) -> None:
        user_facade, _ = authorized_user

        for _ in range(2):
            await user_facade.account_create()

        wrapper = await user_facade.account_create(strict=False)

        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(BackendErrorTemplate.MAX_ACCOUNTS_REACHED)
        assertions.as_http().has_status_code(HTTPStatus.CONFLICT)

    @allure.story(AllureStory.ACCOUNT_DEPOSIT)
    @pytest.mark.asyncio
    async def test_deposit_out_of_limits_rejected(
        self,
        authorized_account: AuthorizedAccount,
        deposit_violations: list[tuple[Decimal, str]],
        response_assertions: DepositAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        user_facade, account = authorized_account

        for amount, expected_error in deposit_violations:
            with subtests.test(msg=f"deposit amount={amount}"):
                wrapper = await user_facade.account_deposit(
                    AccountDepositRequestSchema(
                        account_id=account.id,
                        amount=amount,
                    ),
                    strict=False,
                )

                assertions = response_assertions(wrapper)
                assertions.is_failed()
                assertions.has_error_message(expected_error)
                assertions.as_http().has_status_code(HTTPStatus.BAD_REQUEST)

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @pytest.mark.asyncio
    async def test_transfer_out_of_limits_rejected(
        self,
        funded_accounts: FundedAccounts,
        transfer_violations: list[tuple[Decimal, str]],
        response_assertions: TransferAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        user_facade, source, target = funded_accounts

        for amount, expected_error in transfer_violations:
            with subtests.test(msg=f"transfer amount={amount}"):
                wrapper = await user_facade.account_transfer(
                    AccountTransferRequestSchema(
                        from_account_id=source.id,
                        to_account_id=target.id,
                        amount=amount,
                    ),
                    strict=False,
                )

                assertions = response_assertions(wrapper)
                assertions.is_failed()
                assertions.has_error_message(expected_error)
                assertions.as_http().has_status_code(HTTPStatus.BAD_REQUEST)

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @pytest.mark.asyncio
    async def test_transfer_exceeding_balance_rejected(
        self,
        funded_accounts: FundedAccounts,
        exceeding_transfer_amount: Decimal,
        response_assertions: TransferAssertions,
    ) -> None:
        user_facade, source, target = funded_accounts

        wrapper = await user_facade.account_transfer(
            AccountTransferRequestSchema(
                from_account_id=source.id,
                to_account_id=target.id,
                amount=exceeding_transfer_amount,
            ),
            strict=False,
        )

        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(BackendErrorTemplate.INSUFFICIENT_FUNDS)
        assertions.as_http().has_status_code(HTTPStatus.UNPROCESSABLE_ENTITY)
