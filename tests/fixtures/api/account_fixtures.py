from collections.abc import AsyncIterable
from decimal import Decimal

import pytest_asyncio

from api.application.admin_facade import AdminFacade
from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    CreateAccountResponseSchema,
)
from api.domain.models.admin_schema import CreateUserResponseSchema
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.registries.user_role_dto import UserRole
from tests.utils.generators.user_generator import UserGenerator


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
                username=user.username,
                password=user.password,
            )
        )
        yield (user_facade, user)
    finally:
        await admin_facade.delete_user_by_id(user_id=user.id, strict=False)


@pytest_asyncio.fixture
async def account(user_facade: UserFacade) -> CreateAccountResponseSchema:
    return await user_facade.account_create()


@pytest_asyncio.fixture
async def two_accounts(
    user_facade: UserFacade,
) -> tuple[CreateAccountResponseSchema, CreateAccountResponseSchema]:
    first = await user_facade.account_create()
    second = await user_facade.account_create()
    return (first, second)


@pytest_asyncio.fixture
async def funded_account(
    user_facade: UserFacade,
    account: CreateAccountResponseSchema,
) -> CreateAccountResponseSchema:
    await user_facade.account_deposit(
        AccountDepositRequestSchema(
            account_id=account.id,
            amount=Decimal("5000")
        )
    )
    return account
