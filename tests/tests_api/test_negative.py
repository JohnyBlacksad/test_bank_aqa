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
from api.domain.models.auth_schema import (
    AuthUserRequestSchema,
    AuthUserResponseSchema,
)
from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
    RepayCreditRequestSchema,
    RepayCreditResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from tests.assertions.transport.response import ResponseAssertions
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.business_rules import BackendErrorTemplate, BankLimits

AuthorizedAccount = tuple[
    UserFacade,
    CreateAccountResponseSchema,
]
FundedAccounts = tuple[
    UserFacade,
    CreateAccountResponseSchema,
    CreateAccountResponseSchema,
]
ActiveCredit = tuple[
    UserFacade,
    CreateAccountResponseSchema,
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
]
AuthAssertions = Callable[[ResponseWrapper[AuthUserResponseSchema]], ResponseAssertions[AuthUserResponseSchema]]
DepositAssertions = Callable[
    [ResponseWrapper[AccountDepositResponseSchema]],
    ResponseAssertions[AccountDepositResponseSchema],
]
TransferAssertions = Callable[
    [ResponseWrapper[AccountTransferResponseSchema]],
    ResponseAssertions[AccountTransferResponseSchema],
]
CreditRequestAssertions = Callable[
    [ResponseWrapper[CreateCreditResponseSchema]],
    ResponseAssertions[CreateCreditResponseSchema],
]
RepayAssertions = Callable[
    [ResponseWrapper[RepayCreditResponseSchema]],
    ResponseAssertions[RepayCreditResponseSchema],
]


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.AUTH)
@pytest.mark.regress
@pytest.mark.fast
@pytest.mark.auth
class TestNegativeAuth:
    @allure.story(AllureStory.LOGIN)
    @pytest.mark.asyncio
    async def test_login_with_invalid_password_reject(
        self,
        registered_user: CreateUserResponseSchema,
        user_facade: UserFacade,
        invalid_password: str,
        response_assertions: AuthAssertions,
    ) -> None:
        wrapper = await user_facade.authorization(
            AuthUserRequestSchema(
                username=registered_user.username,
                password=invalid_password,
            ),
            strict=False,
        )

        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(BackendErrorTemplate.INVALID_CREDENTIALS)
        assertions.as_http().has_status_code(HTTPStatus.UNAUTHORIZED)


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ACCOUNTS)
@pytest.mark.regress
@pytest.mark.fast
@pytest.mark.accounts
class TestNegativeAccounts:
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
            with subtests.test(msg=f"deposint amount{amount}"):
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


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.CREDIT)
@pytest.mark.regress
@pytest.mark.fast
@pytest.mark.credit
class TestNegativeCredit:
    @allure.story(AllureStory.CREDIT_REQUEST)
    @pytest.mark.asyncio
    async def test_credit_forbidden_for_regular_user(
        self,
        authorized_account: AuthorizedAccount,
        credit_amount: Decimal,
        credit_term_months: int,
        response_assertions: CreditRequestAssertions,
    ) -> None:
        user_facade, account = authorized_account

        wrapper = await user_facade.create_credit(
            CreateCreditRequestSchema(
                account_id=account.id,
                amount=credit_amount,
                term_months=credit_term_months,
            ),
            strict=False,
        )

        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(BackendErrorTemplate.CREDIT_ROLE_REQUIRED)
        assertions.as_http().has_status_code(HTTPStatus.FORBIDDEN)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @pytest.mark.asyncio
    async def test_credit_amount_max_reject(
        self,
        credit_account: AuthorizedAccount,
        credit_amount_violation: tuple[Decimal, str],
        credit_term_months: int,
        response_assertions: CreditRequestAssertions,
    ) -> None:
        user_facade, account = credit_account
        amount, expected_error = credit_amount_violation

        wrapper = await user_facade.create_credit(
            CreateCreditRequestSchema(
                account_id=account.id,
                amount=amount,
                term_months=credit_term_months,
            ),
            strict=False,
        )

        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(expected_error)
        assertions.as_http().has_status_code(HTTPStatus.BAD_REQUEST)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @pytest.mark.asyncio
    async def test_credit_term_above_max_rejected(
        self,
        credit_account: AuthorizedAccount,
        credit_amount: Decimal,
        credit_term_violation: tuple[int, str],
        response_assertions: CreditRequestAssertions,
    ) -> None:
        user_facade, account = credit_account
        term_months, expected_error = credit_term_violation

        wrapper = await user_facade.create_credit(
            CreateCreditRequestSchema(
                account_id=account.id,
                amount=credit_amount,
                term_months=term_months,
            ),
            strict=False,
        )
        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(expected_error)
        assertions.as_http().has_status_code(HTTPStatus.BAD_REQUEST)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @pytest.mark.asyncio
    async def test_second_active_credit_rejected(
        self,
        active_credit: ActiveCredit,
        response_assertions: CreditRequestAssertions,
    ) -> None:
        user_facade, _, request, _ = active_credit

        wrapper = await user_facade.create_credit(request, strict=False)
        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(BackendErrorTemplate.ONE_ACTIVE_CREDIT)
        assertions.as_http().has_status_code(HTTPStatus.NOT_FOUND)

    @allure.story(AllureStory.CREDIT_REPAYMENT)
    @pytest.mark.asyncio
    async def test_partial_repayment_rejected(
        self,
        active_credit: ActiveCredit,
        response_assertions: RepayAssertions,
    ) -> None:
        user_facade, account, _, credit = active_credit

        wrapper = await user_facade.repay_credit(
            RepayCreditRequestSchema(
                credit_id=credit.credit_id,
                account_id=account.id,
                amount=credit.amount / 2,
            ),
            strict=False,
        )
        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(BackendErrorTemplate.REPAYMENT_NOT_ENOUGH)
        assertions.as_http().has_status_code(HTTPStatus.UNPROCESSABLE_ENTITY)

    @allure.story(AllureStory.CREDIT_REPAYMENT)
    @pytest.mark.asyncio
    async def test_repayment_after_credit_closed_rejected(
        self,
        active_credit: ActiveCredit,
        response_assertions: RepayAssertions,
    ) -> None:
        user_facade, account, request, credit = active_credit

        await user_facade.repay_credit(
            RepayCreditRequestSchema(
                credit_id=credit.credit_id,
                account_id=account.id,
                amount=request.amount,
            )
        )

        await user_facade.account_deposit(
            AccountDepositRequestSchema(
                account_id=account.id,
                amount=BankLimits.DEPOSIT_AMOUNT.min,
            )
        )

        wrapper = await user_facade.repay_credit(
            RepayCreditRequestSchema(
                credit_id=credit.credit_id,
                account_id=account.id,
                amount=BankLimits.TRANSFER_AMOUNT.min,
            ),
            strict=False,
        )
        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(BackendErrorTemplate.CREDIT_ALREADY_REPAID)
        assertions.as_http().has_status_code(HTTPStatus.CONFLICT)
