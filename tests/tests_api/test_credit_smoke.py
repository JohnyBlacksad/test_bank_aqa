"""Сквозные проверки кредитования."""

from decimal import Decimal

import allure
import pytest

from api.domain.models.accounts_schema import AccountTransferRequestSchema
from api.domain.models.credit_models import CreateCreditRequestSchema, RepayCreditRequestSchema
from api.registries.transaction_types import TransactionType
from tests.assertions.domain.account_assertions import AccountAssertions
from tests.assertions.domain.credit_assertions import CreditAssertions
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.errors.accounts import AccountErrors
from tests.registries.limits import BankLimits
from tests.registries.markers.common_markers import TestMarker
from tests.types import ActiveCredit, AuthorizedAccount, RepayAssertions


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.CREDIT)
@marks(TestMarker.CREDIT, TestMarker.SMOKE, TestMarker.REGRESS, TestMarker.FAST)
class TestCreditSmoke:
    """Базовые позитивные сценарии кредитования."""

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Жизненный цикл кредита: заявка и полное погашение")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.asyncio
    async def test_credit_lifecycle_request_and_repayment(
        self,
        credit_account: AuthorizedAccount,
        credit_amount: Decimal,
        credit_term_months: int,
        credit_assertions: CreditAssertions,
    ) -> None:
        """Проверяет полный цикл кредита: заявка, погашение и запись в истории."""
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

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Проверка минимальной суммы кредита")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_min_credit_amount_request(
        self,
        credit_account: AuthorizedAccount,
        credit_term_months: int,
        credit_assertions: CreditAssertions,
    ) -> None:
        """Проверка границы значения минимальной суммы кредита.

        Заявка на минимально допустимую сумму должна быть принята.
        """
        user_facade, account = credit_account
        amount = BankLimits.CREDIT_AMOUNT.min

        request = CreateCreditRequestSchema(
            account_id=account.id,
            amount=amount,
            term_months=credit_term_months,
        )

        response = await user_facade.create_credit(request=request)

        credit_assertions.credit_created(actual=response, expected_request=request)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Проверка максимальной суммы кредита")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_max_credit_amount_request(
        self,
        credit_account: AuthorizedAccount,
        credit_term_months: int,
        credit_assertions: CreditAssertions,
    ) -> None:
        """Проверка границы значения максимальной суммы кредита.

        Заявка на максимально допустимую сумму должна быть принята.
        """
        user_facade, account = credit_account
        amount = BankLimits.CREDIT_AMOUNT.max

        request = CreateCreditRequestSchema(
            account_id=account.id,
            amount=amount,
            term_months=credit_term_months,
        )

        response = await user_facade.create_credit(request=request)

        credit_assertions.credit_created(actual=response, expected_request=request)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Проверка минимального срока кредита")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_min_credit_term_request(
        self,
        credit_account: AuthorizedAccount,
        credit_amount: Decimal,
        credit_assertions: CreditAssertions,
    ) -> None:
        """Проверка границы значения минимального срока кредита.

        Заявка с минимально допустимым сроком должна быть принята.
        """
        user_facade, account = credit_account
        term_months = BankLimits.CREDIT_TERM_MONTHS.min

        request = CreateCreditRequestSchema(
            account_id=account.id,
            amount=credit_amount,
            term_months=term_months,
        )

        response = await user_facade.create_credit(request=request)

        credit_assertions.credit_created(actual=response, expected_request=request)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Проверка максимального срока кредита")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_max_credit_term_request(
        self,
        credit_account: AuthorizedAccount,
        credit_amount: Decimal,
        credit_assertions: CreditAssertions,
    ) -> None:
        """Проверка границы значения максимального срока кредита.

        Заявка с максимально допустимым сроком должна быть принята.
        """
        user_facade, account = credit_account
        term_months = BankLimits.CREDIT_TERM_MONTHS.max

        request = CreateCreditRequestSchema(
            account_id=account.id,
            amount=credit_amount,
            term_months=term_months,
        )

        response = await user_facade.create_credit(request=request)

        credit_assertions.credit_created(actual=response, expected_request=request)

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("Сумма кредита зачисляется на баланс счета")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_credit_amount_credited_to_balance(
        self,
        active_credit: ActiveCredit,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет, что сумма кредита зачисляется на счет пользователя.

        Баланс после выдачи кредита обязан вырасти на сумму кредита, а история
        счета содержать выдачу как отдельную операцию.
        """
        user_facade, account, _, credit = active_credit

        account_assertions.primitives.equals(
            msg=f"Баланс вырос на сумму кредита {credit.amount}",
            actual=credit.balance,
            expected=account.balance + credit.amount,
        )

        history = await user_facade.account_transactions(account_id=account.id)

        account_assertions.transactions_match_operations(
            actual=history,
            expected=[(TransactionType.CREDIT_ISSUANCE, credit.amount)],
        )

    @allure.story(AllureStory.CREDIT_REPAYMENT)
    @allure.title("Погашение кредита отражается в истории счета")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_credit_repayment_in_account_history(
        self,
        active_credit: ActiveCredit,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет, что погашение кредита в историю счета.

        Кредит гасится полностью, после чего история счета обязана
        содержать погашение как отдельную операцию.
        """
        user_facade, account, request, credit = active_credit

        await user_facade.repay_credit(
            RepayCreditRequestSchema(
                credit_id=credit.credit_id,
                account_id=account.id,
                amount=request.amount,
            )
        )

        history = await user_facade.account_transactions(account_id=account.id)

        account_assertions.transactions_match_operations(
            actual=history,
            expected=[
                (TransactionType.CREDIT_ISSUANCE, credit.amount),
                (TransactionType.CREDIT_REPAYMENT, -request.amount),
            ],
        )

    @allure.story(AllureStory.CREDIT_REPAYMENT)
    @allure.title("Погашение кредита списывает средства с счета")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_credit_repayment_decreases_balance(
        self,
        active_credit: ActiveCredit,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет, что погашение кредита списывает сумму с баланса счета.

        Кредит гасится полностью, после чего баланс счета уменьшается
        на сумму погашения.
        """
        user_facade, account, request, credit = active_credit

        await user_facade.repay_credit(
            RepayCreditRequestSchema(
                credit_id=credit.credit_id,
                account_id=account.id,
                amount=request.amount,
            )
        )

        history = await user_facade.account_transactions(account_id=account.id)

        account_assertions.primitives.equals(
            msg=f"Баланс уменьшился на сумму погашения {request.amount}",
            actual=history.balance,
            expected=credit.balance - request.amount,
        )

    @allure.story(AllureStory.CREDIT_REQUEST)
    @allure.title("История кредитов содержит оформленный кредит с данными зявки")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_credit_history_matches_request(
        self,
        active_credit: ActiveCredit,
        credit_assertions: CreditAssertions,
    ) -> None:
        """Проверяет, что оформленный кредит сохраняется в истории с данными заявки.

        Проверяется корректность сохраненния данных о кредите. Счет, сумма и срок.
        """
        user_facade, _, request, credit = active_credit

        history = await user_facade.get_credit_history()

        credit_assertions.history_contains_credit(
            actual=history,
            expected_credit_id=credit.credit_id,
            expected_request=request,
        )

    @allure.story(AllureStory.CREDIT_REPAYMENT)
    @allure.title("Погашение кредита при нехватке средств отклоняется")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_credit_repayment_without_funds_rejected(
        self,
        credit_account: AuthorizedAccount,
        credit_term_months: int,
        response_assertions: RepayAssertions,
    ) -> None:
        """Проверяет, что погашение кредита без средств на счет отклоняется.

        Кредит оформляется на минимальную сумму, средства переводятся
        на другой счет того же пользователя, после чего погашение
        отколняется с ошибкой о нехватке средств.
        """
        user_facade, account = credit_account
        amount = BankLimits.CREDIT_AMOUNT.min

        credit = await user_facade.create_credit(
            CreateCreditRequestSchema(
                account_id=account.id,
                amount=amount,
                term_months=credit_term_months,
            ),
        )

        second_account = await user_facade.account_create()

        await user_facade.account_transfer(
            AccountTransferRequestSchema(
                from_account_id=account.id,
                to_account_id=second_account.id,
                amount=amount,
            ),
        )

        wrapper = await user_facade.repay_credit(
            RepayCreditRequestSchema(
                credit_id=credit.credit_id,
                account_id=account.id,
                amount=amount,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(AccountErrors.INSUFFICIENT_FUNDS)
