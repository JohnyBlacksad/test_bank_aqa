from decimal import Decimal

import pytest
import pytest_asyncio

from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    CreateAccountResponseSchema,
)
from api.domain.models.admin_schema import (
    CreateUserResponseSchema,
)
from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
)
from tests.registries.business_rules import BackendErrorTemplate, BankLimits
from tests.utils.generators.amount_generator import AmountGenerator
from tests.utils.generators.user_generator import UserGenerator


@pytest.fixture
def deposit_amount() -> Decimal:
    return AmountGenerator.deposit_amount()


@pytest.fixture
def transfer_amount(deposit_amount: Decimal) -> Decimal:
    return AmountGenerator.transfer_amount_within(available=deposit_amount)


@pytest.fixture
def credit_amount() -> Decimal:
    return AmountGenerator.credit_amount()


@pytest.fixture
def credit_term_months() -> int:
    return AmountGenerator.credit_term_months()


@pytest.fixture
def invalid_password() -> str:
    return UserGenerator.generate_valid_password()


@pytest.fixture
def deposit_violations() -> list[tuple[Decimal, str]]:
    limits = BankLimits.DEPOSIT_AMOUNT
    range_error = BackendErrorTemplate.DEPOSIT_AMOUNT_RANGE.format(
        min=limits.min,
        max=limits.max,
    )

    return [
        (limits.min - 1, range_error),
        (limits.max + 1, range_error),
        (Decimal("0"), BackendErrorTemplate.DEPOSIT_AMOUNT_POSITIVE),
    ]


@pytest.fixture
def transfer_violations() -> list[tuple[Decimal, str]]:
    limits = BankLimits.TRANSFER_AMOUNT
    range_error = BackendErrorTemplate.TRANSFER_AMOUNT_RANGE.format(
        min=limits.min,
        max=limits.max,
    )
    return [
        (limits.min - 1, range_error),
        (limits.max + 1, range_error),
    ]


@pytest_asyncio.fixture
async def credit_amount_violation() -> list[tuple[Decimal, str]]:
    limits = BankLimits.CREDIT_AMOUNT
    amount_error = BackendErrorTemplate.CREDIT_AMOUNT_RANGE.format(min=limits.min, max=limits.max)

    return [
        (limits.min - 1, amount_error),
        (limits.max + 1, amount_error),
    ]


@pytest.fixture
def credit_term_violation() -> list[tuple[int, str]]:
    limits = BankLimits.CREDIT_TERM_MONTHS
    term_error = BackendErrorTemplate.CREDIT_TERM_RANGE.format(
        min=limits.min,
        max=limits.max,
    )

    return [
        (limits.min - 1, term_error),
        (limits.max + 1, term_error),
    ]


@pytest.fixture
def repeat_repayment_amount(deposit_amount: Decimal) -> Decimal:
    return AmountGenerator.repayment_amount_within(available=deposit_amount)


@pytest_asyncio.fixture
async def authorized_account(
    authorized_user: tuple[UserFacade, CreateUserResponseSchema],
) -> tuple[UserFacade, CreateAccountResponseSchema]:
    user_facade, _ = authorized_user
    account = await user_facade.account_create()
    return (user_facade, account)


@pytest_asyncio.fixture
async def funded_accounts(
    authorized_user: tuple[UserFacade, CreateUserResponseSchema],
    deposit_amount: Decimal,
) -> tuple[UserFacade, CreateAccountResponseSchema, CreateAccountResponseSchema]:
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
async def exceeding_transfer_amount(
    deposit_amount: Decimal,
) -> Decimal:
    return AmountGenerator.transfer_amount_exceeding(available=deposit_amount)


@pytest_asyncio.fixture
async def credit_account(
    credit_user: tuple[UserFacade, CreateUserResponseSchema],
) -> tuple[UserFacade, CreateAccountResponseSchema]:
    user_facade, _ = credit_user
    account = await user_facade.account_create()
    return (user_facade, account)


@pytest_asyncio.fixture
async def active_credit(
    credit_account: tuple[UserFacade, CreateAccountResponseSchema],
    credit_amount: Decimal,
    credit_term_months: int,
) -> tuple[UserFacade, CreateAccountResponseSchema, CreateCreditRequestSchema, CreateCreditResponseSchema]:
    user_facade, account = credit_account
    request = CreateCreditRequestSchema(
        account_id=account.id,
        amount=credit_amount,
        term_months=credit_term_months,
    )

    credit = await user_facade.create_credit(request)

    return (user_facade, account, request, credit)
