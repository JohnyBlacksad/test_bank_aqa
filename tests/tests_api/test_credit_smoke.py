from decimal import Decimal

import allure
import pytest

from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import CreateAccountResponseSchema
from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    RepayCreditRequestSchema,
)
from tests.assertions.domain.credit_assertions import CreditAssertions
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite

AuthorizedAccount = tuple[UserFacade, CreateAccountResponseSchema]


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.CREDIT)
@pytest.mark.smoke
@pytest.mark.regress
@pytest.mark.fast
@pytest.mark.credit
class TestCreditSmoke:
    @allure.story(AllureStory.CREDIT_REQUEST)
    @pytest.mark.asyncio
    async def test_credit_lifecycle_request_and_repayment(
        self,
        credit_account: AuthorizedAccount,
        credit_amount: Decimal,
        credit_term_months: int,
        credit_assertions: CreditAssertions,
    ) -> None:
        user_facade, account = credit_account

        request = CreateCreditRequestSchema(
            account_id=account.id,
            amount=credit_amount,
            term_months=credit_term_months,
        )

        credit = await user_facade.create_credit(request)
        credit_assertions.credit_created(actual=credit, expected_request=request)

        repaid = await user_facade.repay_credit(
            RepayCreditRequestSchema(
                credit_id=credit.credit_id,
                account_id=account.id,
                amount=request.amount,
            )
        )

        credit_assertions.credit_repaid(
            actual=repaid,
            expected_credit_id=credit.credit_id,
            expected_amount=request.amount,
        )

        history = await user_facade.get_credit_history()

        credit_assertions.history_contains_credit_id(actual=history, expected_credit_id=credit.credit_id)
