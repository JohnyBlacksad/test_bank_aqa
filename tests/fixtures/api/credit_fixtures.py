from collections.abc import AsyncIterable
from decimal import Decimal

import pytest
import pytest_asyncio

from api.application.admin_facade import AdminFacade
from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import CreateAccountResponseSchema
from api.domain.models.admin_schema import CreateUserResponseSchema
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
)
from api.registries.user_role_dto import UserRole
from tests.registries.errors.credit import CreditErrors
from tests.registries.limits import BankLimits
from tests.types import Violation
from tests.utils.cleanup import cleanup_user
from tests.utils.generators.amount_generator import AmountGenerator
from tests.utils.generators.user_generator import UserGenerator


@pytest.fixture
def credit_amount() -> Decimal:
    return AmountGenerator.credit_amount()


@pytest.fixture
def credit_term_months() -> int:
    return AmountGenerator.credit_term_months()


@pytest.fixture
def credit_amount_violation() -> list[Violation[Decimal]]:
    limits = BankLimits.CREDIT_AMOUNT
    amount_error = CreditErrors.AMOUNT_RANGE.format(min=limits.min, max=limits.max)

    return [
        Violation(limits.min - 1, CreditErrors.AMOUNT_RANGE, amount_error),
        Violation(limits.max + 1, CreditErrors.AMOUNT_RANGE, amount_error),
    ]


@pytest.fixture
def credit_term_violation() -> list[Violation[int]]:
    limits = BankLimits.CREDIT_TERM_MONTHS
    term_error = CreditErrors.TERM_RANGE.format(
        min=limits.min,
        max=limits.max,
    )

    return [
        Violation(limits.min - 1, CreditErrors.TERM_RANGE, term_error),
        Violation(limits.max + 1, CreditErrors.TERM_RANGE, term_error),
    ]


@pytest.fixture
def repeat_repayment_amount(deposit_amount: Decimal) -> Decimal:
    return AmountGenerator.repayment_amount_within(available=deposit_amount)


@pytest_asyncio.fixture
async def credit_user(
    admin_facade: AdminFacade,
    user_facade: UserFacade,
) -> AsyncIterable[tuple[UserFacade, CreateUserResponseSchema]]:
    payload = UserGenerator.generate_valid_user(user_role=UserRole.CREDIT_USER)
    user = await admin_facade.create_user(payload)

    try:
        await user_facade.authorization(
            AuthUserRequestSchema(
                username=payload.username,
                password=payload.password,
            )
        )
        yield (user_facade, user)
    finally:
        await cleanup_user(admin_facade, user.id)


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
