from collections.abc import Callable
from decimal import Decimal
from http import HTTPStatus

import allure
import pytest

from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    CreateAccountResponseSchema,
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
from tests.registries.business_rules import BackendErrorTemplate

AuthorizedAccount = tuple[
    UserFacade,
    CreateAccountResponseSchema,
]
ActiveCredit = tuple[
    UserFacade,
    CreateAccountResponseSchema,
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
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
    async def test_credit_amount_out_of_limits_rejected(
        self,
        credit_account: AuthorizedAccount,
        credit_amount_violation: list[tuple[Decimal, str]],
        credit_term_months: int,
        response_assertions: CreditRequestAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        user_facade, account = credit_account

        for amount, expected_error in credit_amount_violation:
            with subtests.test(msg=f"credit amount={amount}"):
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
    async def test_credit_term_out_of_limits_rejected(
        self,
        credit_account: AuthorizedAccount,
        credit_amount: Decimal,
        credit_term_violation: list[tuple[int, str]],
        response_assertions: CreditRequestAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        user_facade, account = credit_account

        for term_months, expected_error in credit_term_violation:
            with subtests.test(msg=f"credit term={term_months}"):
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
        deposit_amount: Decimal,
        repeat_repayment_amount: Decimal,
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
                amount=deposit_amount,
            )
        )

        wrapper = await user_facade.repay_credit(
            RepayCreditRequestSchema(
                credit_id=credit.credit_id,
                account_id=account.id,
                amount=repeat_repayment_amount,
            ),
            strict=False,
        )
        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(BackendErrorTemplate.CREDIT_ALREADY_REPAID)
        assertions.as_http().has_status_code(HTTPStatus.CONFLICT)
