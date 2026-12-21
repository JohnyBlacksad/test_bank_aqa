"""Позитивные проверки создания счёта."""

from decimal import Decimal

import allure
import pytest

from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    AccountTransferRequestSchema,
    CreateAccountResponseSchema,
)
from api.domain.models.admin_schema import CreateUserResponseSchema
from api.registries.transaction_types import TransactionType
from tests.assertions.domain.account_assertions import AccountAssertions
from tests.decorators import marks
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.limits import BankLimits
from tests.registries.markers.common_markers import TestMarker
from tests.types import AuthorizedAccount, AuthorizedUser, FundedAccounts


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.ACCOUNTS)
@marks(TestMarker.ACCOUNTS, TestMarker.REGRESS, TestMarker.FAST)
class TestAccounts:
    """Позитивные сценарии операций со счетами."""

    @allure.story(AllureStory.ACCOUNT_CREATION)
    @allure.title("Создание банковского счёта авторизованным пользователем")
    @allure.severity(allure.severity_level.CRITICAL)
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
    @allure.severity(allure.severity_level.CRITICAL)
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
            msg=f"Баланс peer увеличился на {transfer_amount}",
            actual=peer_history.balance,
            expected=peer_account.balance + transfer_amount,
        )

    @allure.story(AllureStory.ACCOUNT_DEPOSIT)
    @allure.title("Проверка минимальной суммы пополнения счета")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_min_deposit_limit_account(
        self,
        authorized_account: tuple[UserFacade, CreateAccountResponseSchema],
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверка границы значения минимальной суммы пополнения баланса.

        При пополнении на минимально допустимое значение ожидаем успешный ответ
        и корректное отображение баланса после пополнения.
        """
        user, account = authorized_account
        amount = BankLimits.DEPOSIT_AMOUNT.min
        response = await user.account_deposit(
            AccountDepositRequestSchema(
                account_id=account.id,
                amount=amount,
            )
        )

        account_assertions.deposit_applied(
            actual=response,
            deposited_amount=amount,
            previous_balance=account.balance,
        )

    @allure.story(AllureStory.ACCOUNT_DEPOSIT)
    @allure.title("Проверка максимальной суммы пополнения счета")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_max_deposit_limit_account(
        self,
        authorized_account: tuple[UserFacade, CreateAccountResponseSchema],
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверка границы значения максимальной суммы пополнения баланса.

        При пополнении на максимально допустимое значение ожидаем успешный ответ
        и корректное отображение баланса после пополнения.
        """
        user, account = authorized_account
        amount = BankLimits.DEPOSIT_AMOUNT.max
        response = await user.account_deposit(
            AccountDepositRequestSchema(
                account_id=account.id,
                amount=amount,
            )
        )

        account_assertions.deposit_applied(
            actual=response,
            deposited_amount=amount,
            previous_balance=account.balance,
        )

    @allure.story(AllureStory.ACCOUNT_DEPOSIT)
    @allure.title("Множественные пополнения одного счета накапливаются")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_multiple_deposit_accumulate(
        self,
        authorized_account: AuthorizedAccount,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет, что количество пополнений не ограничено.

        Два пополнения подряд, на минимальной и максимальной допустимых суммах.
        Баланс обязан вырасти на их сумму, а история содержать в себе операции
        как отдельные записи.
        """
        user, account = authorized_account
        first_amount = BankLimits.DEPOSIT_AMOUNT.min

        first_response = await user.account_deposit(
            AccountDepositRequestSchema(
                account_id=account.id,
                amount=first_amount,
            )
        )

        second_amount = BankLimits.DEPOSIT_AMOUNT.max

        second_response = await user.account_deposit(
            AccountDepositRequestSchema(
                account_id=account.id,
                amount=second_amount,
            )
        )

        account_assertions.deposit_applied(
            actual=second_response,
            deposited_amount=second_amount,
            previous_balance=first_response.balance,
        )

        history = await user.account_transactions(account_id=account.id)

        account_assertions.transactions_count(actual=history, expected=2)
        account_assertions.transactions_contain_types(actual=history, expected_types={TransactionType.DEPOSIT})

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @allure.title("Проверка минимальной суммы перевода")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_min_transfer_limit_account(
        self,
        authorized_account: AuthorizedAccount,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверка границы значения минимальной суммы перевода.

        Перевод на минимально допустимую сумму должен быть принят, а баланс
        отправителя уменьшиться на эту сумму.
        """
        user, source = authorized_account
        target = await user.account_create()

        deposit = await user.account_deposit(
            AccountDepositRequestSchema(account_id=source.id, amount=BankLimits.DEPOSIT_AMOUNT.min)
        )

        transfer_amount = BankLimits.TRANSFER_AMOUNT.min

        transferred = await user.account_transfer(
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
            previous_from_balance=deposit.balance,
        )

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @allure.title("Проверка максимальной суммы перевода")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_max_transfer_limit_account(
        self,
        authorized_account: AuthorizedAccount,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверка границы значения максимальной суммы перевода.

        Перевод на максимально допустимую сумму должен быть принят, а баланс
        отправителя уменьшиться на эту сумму.
        """
        user, source = authorized_account
        target = await user.account_create()

        for _ in range(2):
            await user.account_deposit(
                AccountDepositRequestSchema(account_id=source.id, amount=BankLimits.DEPOSIT_AMOUNT.max)
            )

        transaction = await user.account_transactions(account_id=source.id)
        transfer_amount = BankLimits.TRANSFER_AMOUNT.max

        transferred = await user.account_transfer(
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
            previous_from_balance=transaction.balance,
        )

    @allure.story(AllureStory.ACCOUNT_TRANSFER)
    @allure.title("Множественные переводы одного счета выполняются")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.asyncio
    async def test_multiple_transfers_accumulate(
        self,
        authorized_account: AuthorizedAccount,
        account_assertions: AccountAssertions,
    ) -> None:
        """Проверяет, что количество переводов не ограничено.

        Два перевода подряд на минимально допустимой сумме. Баланс отправителя
        уменьшается на их сумму, а история содержит обе записи как отдельные операции.
        """
        user, source = authorized_account
        target = await user.account_create()

        deposit = await user.account_deposit(
            AccountDepositRequestSchema(
                account_id=source.id,
                amount=BankLimits.DEPOSIT_AMOUNT.max,
            )
        )

        transfer_amount = BankLimits.TRANSFER_AMOUNT.min
        expected_balance = deposit.balance

        for _ in range(2):
            transferred = await user.account_transfer(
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
                previous_from_balance=expected_balance,
            )

            expected_balance -= transfer_amount

        history = await user.account_transactions(account_id=source.id)

        account_assertions.transactions_match_operations(
            actual=history,
            expected=[
                (TransactionType.DEPOSIT, BankLimits.DEPOSIT_AMOUNT.max),
                (TransactionType.TRANSFER_OUT, -transfer_amount),
                (TransactionType.TRANSFER_OUT, -transfer_amount),
            ],
        )

        account_assertions.primitives.equals(
            msg=f"Баланс отправителя уменьшился до {expected_balance}",
            actual=history.balance,
            expected=expected_balance,
        )
