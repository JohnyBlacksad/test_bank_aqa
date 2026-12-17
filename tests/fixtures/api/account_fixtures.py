"""Фикстуры операций со счетами: суммы, нарушения и подготовленные счета."""

from collections.abc import AsyncIterable
from decimal import Decimal

import pytest
import pytest_asyncio
from dishka import AsyncContainer

from api.application.admin_facade import AdminFacade
from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    CreateAccountResponseSchema,
)
from api.domain.models.admin_schema import CreateUserResponseSchema
from api.domain.models.auth_schema import AuthUserRequestSchema
from di_container.api_provider import USER_COMPONENT
from tests.registries.errors.accounts import AccountErrors
from tests.registries.limits import BankLimits
from tests.types import Violation
from tests.utils.cleanup import cleanup_user
from tests.utils.generators.amount_generator import AmountGenerator
from tests.utils.generators.user_generator import UserGenerator


@pytest.fixture
def deposit_amount() -> Decimal:
    """Случайная сумма пополнения в пределах лимита банка."""
    return AmountGenerator.deposit_amount()


@pytest.fixture
def transfer_amount(deposit_amount: Decimal) -> Decimal:
    """Сумма перевода, не превышающая пополненный баланс."""
    return AmountGenerator.transfer_amount_within(available=deposit_amount)


@pytest.fixture
def exceeding_transfer_amount(deposit_amount: Decimal) -> Decimal:
    """Сумма перевода больше пополненного баланса — для негативной проверки."""
    return AmountGenerator.transfer_amount_exceeding(available=deposit_amount)


@pytest.fixture
def deposit_violations() -> list[Violation[Decimal]]:
    """Некорректные суммы пополнения с ожидаемыми ошибками.

    Включают сумму ниже минимума, выше максимума и ноль; текст ошибки
    диапазона заполняется фактическими границами лимита.
    """
    limits = BankLimits.DEPOSIT_AMOUNT
    range_error = AccountErrors.DEPOSIT_AMOUNT_RANGE.format(
        min=limits.min,
        max=limits.max,
    )

    return [
        Violation(limits.min - 1, AccountErrors.DEPOSIT_AMOUNT_RANGE, range_error),
        Violation(limits.max + 1, AccountErrors.DEPOSIT_AMOUNT_RANGE, range_error),
        Violation(Decimal("0"), AccountErrors.DEPOSIT_AMOUNT_POSITIVE),
    ]


@pytest.fixture
def transfer_violations() -> list[Violation[Decimal]]:
    """Некорректные суммы перевода за границами лимита."""
    limits = BankLimits.TRANSFER_AMOUNT
    range_error = AccountErrors.TRANSFER_AMOUNT_RANGE.format(
        min=limits.min,
        max=limits.max,
    )

    return [
        Violation(limits.min - 1, AccountErrors.TRANSFER_AMOUNT_RANGE, range_error),
        Violation(limits.max + 1, AccountErrors.TRANSFER_AMOUNT_RANGE, range_error),
    ]


@pytest_asyncio.fixture
async def authorized_account(
    authorized_user: tuple[UserFacade, CreateUserResponseSchema],
) -> tuple[UserFacade, CreateAccountResponseSchema]:
    """Авторизованный пользователь и его счёт.

    Счёт создаётся от имени авторизованного пользователя, поэтому фасад и ответ
    возвращаются вместе.
    """
    user_facade, _ = authorized_user
    account = await user_facade.account_create()
    return (user_facade, account)


@pytest_asyncio.fixture
async def funded_accounts(
    authorized_user: tuple[UserFacade, CreateUserResponseSchema],
    deposit_amount: Decimal,
) -> tuple[UserFacade, CreateAccountResponseSchema, CreateAccountResponseSchema]:
    """Пользователь с двумя счетами: источник пополнен на `deposit_amount`.

    Возвращает фасад, счёт-источник и пустой счёт-назначение — их достаточно
    для проверок перевода и истории операций.
    """
    user_facade, _ = authorized_user
    source = await user_facade.account_create()
    target = await user_facade.account_create()

    await user_facade.account_deposit(
        AccountDepositRequestSchema(
            account_id=source.id,
            amount=deposit_amount,
        )
    )

    return (user_facade, source, target)


@pytest_asyncio.fixture
async def peer_user(
    dishka: AsyncContainer,
    admin_facade: AdminFacade,
) -> AsyncIterable[tuple[UserFacade, CreateUserResponseSchema]]:
    """Второй авторизованный пользователь в изолированном контейнере.

    Фасад берется из дочернего контейнера, поэтому получатель имеет свой
    HTTP-клиент и свой токен. Вход отправителя не затирает вход получателя.
    """
    payload = UserGenerator.generate_valid_user()
    user = await admin_facade.create_user(request=payload)

    try:
        async with dishka(context={}) as container:
            facade = await container.get(UserFacade, component=USER_COMPONENT)
            await facade.authorization(
                AuthUserRequestSchema(
                    username=payload.username,
                    password=payload.password,
                )
            )
            yield (facade, user)
    finally:
        await cleanup_user(admin_facade, user.id)
