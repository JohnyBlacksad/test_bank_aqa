"""Негативные проверки кредитных операций."""

from decimal import Decimal

import allure
import pytest

from api.domain.models.accounts_schema import AccountDepositRequestSchema
from api.domain.models.credit_models import CreateCreditRequestSchema, RepayCreditRequestSchema
from tests.assertions.domain.credit_assertions import CreditAssertions
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.errors.credit import CreditErrors
from tests.registries.markers.common_markers import TestMarker
from tests.types import ActiveCredit, AuthorizedAccount, CreditRequestAssertions, RepayAssertions, Violation


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.CREDIT)
@marks(TestMarker.CREDIT, TestMarker.REGRESS, TestMarker.FAST)
class TestNegativeCredit:
    """Негативные сценарии заявок на кредит и погашения.

    Фасады вызываются с `strict=False`, чтобы ошибка банка возвращалась обёрткой
    ответа, а не приводила к исключению в тесте.
    """

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Кредит запрещён пользователю без ROLE_CREDIT")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_credit_forbidden_for_regular_user(
        self,
        authorized_account: AuthorizedAccount,
        credit_amount: Decimal,
        credit_term_months: int,
        response_assertions: CreditRequestAssertions,
    ) -> None:
        """Проверяет отказ пользователю без роли `CREDIT_USER`."""
        user_facade, account = authorized_account

        wrapper = await user_facade.create_credit(
            CreateCreditRequestSchema(
                account_id=account.id,
                amount=credit_amount,
                term_months=credit_term_months,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(CreditErrors.ROLE_REQUIRED)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Кредит вне лимита по сумме отклоняется")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_credit_amount_out_of_limits_rejected(
        self,
        credit_account: AuthorizedAccount,
        credit_amount_violation: list[Violation[Decimal]],
        credit_term_months: int,
        response_assertions: CreditRequestAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        """Проверяет отказ на суммы кредита вне лимита.

        Каждый случай выполняется отдельным подтестом.
        """
        user_facade, account = credit_account

        for violation in credit_amount_violation:
            with subtests.test(msg=f"сумма кредита={violation.value}"):
                wrapper = await user_facade.create_credit(
                    CreateCreditRequestSchema(
                        account_id=account.id,
                        amount=violation.value,
                        term_months=credit_term_months,
                    ),
                    strict=False,
                )

                response_assertions(wrapper).has_error(violation.error, message=violation.message)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Кредит вне лимита по сроку отклоняется")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_credit_term_out_of_limits_rejected(
        self,
        credit_account: AuthorizedAccount,
        credit_amount: Decimal,
        credit_term_violation: list[Violation[int]],
        response_assertions: CreditRequestAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        """Проверяет отказ на сроки кредита вне лимита.

        Каждый случай выполняется отдельным подтестом.
        """
        user_facade, account = credit_account

        for violation in credit_term_violation:
            with subtests.test(msg=f"срок кредита={violation.value}"):
                wrapper = await user_facade.create_credit(
                    CreateCreditRequestSchema(
                        account_id=account.id,
                        amount=credit_amount,
                        term_months=violation.value,
                    ),
                    strict=False,
                )

                response_assertions(wrapper).has_error(violation.error, message=violation.message)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Второй активный кредит отклоняется")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_second_active_credit_rejected(
        self,
        active_credit: ActiveCredit,
        response_assertions: CreditRequestAssertions,
    ) -> None:
        """Проверяет отказ на второй активный кредит того же пользователя.

        Повторно отправляется тот же запрос, что уже оформил кредит.
        """
        user_facade, _, request, _ = active_credit

        wrapper = await user_facade.create_credit(request, strict=False)
        response_assertions(wrapper).has_error(CreditErrors.ONE_ACTIVE_CREDIT)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Кредит на втором счёте отклоняется при активном первом")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_credit_on_second_account_rejected(
        self,
        active_credit: ActiveCredit,
        credit_amount: Decimal,
        credit_term_months: int,
        response_assertions: CreditRequestAssertions,
        credit_assertions: CreditAssertions,
    ) -> None:
        """Проверяет, что лимит кредита действует на пользователя, а не на счёт.

        Кредит запрашивается на новый счёт того же пользователя. Отказ
        подтверждает, что ограничение привязано к пользователю; история
        остаётся с единственным кредитом.
        """
        user_facade, _, _, credit = active_credit

        second_account = await user_facade.account_create()

        wrapper = await user_facade.create_credit(
            CreateCreditRequestSchema(
                account_id=second_account.id,
                amount=credit_amount,
                term_months=credit_term_months,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(CreditErrors.ONE_ACTIVE_CREDIT)

        history = await user_facade.get_credit_history()
        credit_assertions.history_contains_credit_id(
            actual=history,
            expected_credit_id=credit.credit_id,
        )
        credit_assertions.collections.has_length(
            msg="В истории кредита ровно один кредит",
            items=history.credits,
            expected_len=1,
        )

    @allure.story(AllureStory.CREDIT_REPAYMENT)
    @allure.title("Частичное погашение отклоняется")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_partial_repayment_rejected(
        self,
        active_credit: ActiveCredit,
        response_assertions: RepayAssertions,
    ) -> None:
        """Проверяет отказ на частичное погашение: банк требует всю сумму."""
        user_facade, account, _, credit = active_credit

        wrapper = await user_facade.repay_credit(
            RepayCreditRequestSchema(
                credit_id=credit.credit_id,
                account_id=account.id,
                amount=credit.amount / 2,
            ),
            strict=False,
        )
        response_assertions(wrapper).has_error(CreditErrors.REPAYMENT_NOT_ENOUGH)

    @allure.story(AllureStory.CREDIT_REPAYMENT)
    @allure.title("Погашение после закрытия кредита отклоняется")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_repayment_after_credit_closed_rejected(
        self,
        active_credit: ActiveCredit,
        deposit_amount: Decimal,
        repeat_repayment_amount: Decimal,
        response_assertions: RepayAssertions,
    ) -> None:
        """Проверяет отказ на погашение уже закрытого кредита.

        Кредит сначала гасится полностью, счёт пополняется, чтобы отказ был вызван
        состоянием кредита, а не балансом.
        """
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
        response_assertions(wrapper).has_error(CreditErrors.ALREADY_REPAID)
