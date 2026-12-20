"""Негативные проверки операций со счетами."""

from decimal import Decimal

import allure
import pytest

from api.domain.models.accounts_schema import AccountDepositRequestSchema, AccountTransferRequestSchema
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.errors.accounts import AccountErrors
from tests.registries.markers.common_markers import TestMarker
from tests.types import (
    AuthorizedAccount,
    AuthorizedUser,
    CreateAccountAssertions,
    DepositAssertions,
    FundedAccounts,
    TransferAssertions,
    Violation,
)


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ACCOUNTS)
@marks(TestMarker.ACCOUNTS, TestMarker.REGRESS, TestMarker.FAST)
class TestNegativeAccounts:
    """Негативные сценарии операций со счетами.

    Фасады вызываются с `strict=False`, чтобы ошибка банка возвращалась обёрткой
    ответа, а не приводила к исключению в тесте.
    """

    @allure.story(AllureStory.ACCOUNT_CREATION)
    @allure.title("Создание третьего счёта отклоняется (лимит — 2)")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_third_account_rejected(
        self,
        authorized_user: AuthorizedUser,
        response_assertions: CreateAccountAssertions,
    ) -> None:
        """Проверяет отказ на третий счёт: лимит пользователя — два."""
        user_facade, _ = authorized_user

        for _ in range(2):
            await user_facade.account_create()

        wrapper = await user_facade.account_create(strict=False)

        response_assertions(wrapper).has_error(AccountErrors.MAX_ACCOUNTS_REACHED)

    @allure.story(AllureStory.ACCOUNT_DEPOSIT)
    @allure.title("Пополнение вне лимитов отклоняется")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_deposit_out_of_limits_rejected(
        self,
        authorized_account: AuthorizedAccount,
        deposit_violations: list[Violation[Decimal]],
        response_assertions: DepositAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        """Проверяет отказ на суммы пополнения вне лимитов.

        Каждый случай выполняется отдельным подтестом, поэтому одна неудача
        не скрывает остальные.
        """
        user_facade, account = authorized_account

        for violation in deposit_violations:
            with subtests.test(msg=f"сумма пополнения={violation.value}"):
                wrapper = await user_facade.account_deposit(
                    AccountDepositRequestSchema(
                        account_id=account.id,
                        amount=violation.value,
                    ),
                    strict=False,
                )

                response_assertions(wrapper).has_error(violation.error, message=violation.message)

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @allure.title("Перевод вне лимитов отклоняется")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_transfer_out_of_limits_rejected(
        self,
        funded_accounts: FundedAccounts,
        transfer_violations: list[Violation[Decimal]],
        response_assertions: TransferAssertions,
        subtests: pytest.Subtests,
    ) -> None:
        """Проверяет отказ на суммы перевода вне лимитов.

        Каждый случай выполняется отдельным подтестом.
        """
        user_facade, source, target = funded_accounts

        for violation in transfer_violations:
            with subtests.test(msg=f"сумма перевода={violation.value}"):
                wrapper = await user_facade.account_transfer(
                    AccountTransferRequestSchema(
                        from_account_id=source.id,
                        to_account_id=target.id,
                        amount=violation.value,
                    ),
                    strict=False,
                )

                response_assertions(wrapper).has_error(violation.error, message=violation.message)

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @allure.title("Перевод сверх баланса отклоняется")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.asyncio
    async def test_transfer_exceeding_balance_rejected(
        self,
        funded_accounts: FundedAccounts,
        exceeding_transfer_amount: Decimal,
        response_assertions: TransferAssertions,
    ) -> None:
        """Проверяет отказ на перевод больше баланса источника."""
        user_facade, source, target = funded_accounts

        wrapper = await user_facade.account_transfer(
            AccountTransferRequestSchema(
                from_account_id=source.id,
                to_account_id=target.id,
                amount=exceeding_transfer_amount,
            ),
            strict=False,
        )

        response_assertions(wrapper).has_error(AccountErrors.INSUFFICIENT_FUNDS)
