from collections.abc import Callable
from typing import NamedTuple

from api.application.user_facade import UserFacade
from api.domain.models.accounts_schema import (
    AccountDepositResponseSchema,
    AccountTransferResponseSchema,
    CreateAccountResponseSchema,
)
from api.domain.models.admin_schema import CreateUserResponseSchema, GetUsersResponseSchema
from api.domain.models.auth_schema import AuthUserResponseSchema
from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
    RepayCreditResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from tests.assertions.transport.response import ResponseAssertions
from tests.registries.errors.base import BankError


class Violation[ValueT](NamedTuple):
    value: ValueT
    error: BankError
    message: str | None = None


AuthorizedUser = tuple[UserFacade, CreateUserResponseSchema]
AuthorizedAccount = tuple[UserFacade, CreateAccountResponseSchema]
FundedAccounts = tuple[UserFacade, CreateAccountResponseSchema, CreateAccountResponseSchema]
ActiveCredit = tuple[
    UserFacade,
    CreateAccountResponseSchema,
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
]

AuthAssertions = Callable[[ResponseWrapper[AuthUserResponseSchema]], ResponseAssertions[AuthUserResponseSchema]]
CreateAccountAssertions = Callable[
    [ResponseWrapper[CreateAccountResponseSchema]],
    ResponseAssertions[CreateAccountResponseSchema],
]
DepositAssertions = Callable[
    [ResponseWrapper[AccountDepositResponseSchema]],
    ResponseAssertions[AccountDepositResponseSchema],
]
TransferAssertions = Callable[
    [ResponseWrapper[AccountTransferResponseSchema]],
    ResponseAssertions[AccountTransferResponseSchema],
]
UserListAssertions = Callable[
    [ResponseWrapper[list[GetUsersResponseSchema]]],
    ResponseAssertions[list[GetUsersResponseSchema]],
]
CreateUserAssertions = Callable[
    [ResponseWrapper[CreateUserResponseSchema]],
    ResponseAssertions[CreateUserResponseSchema],
]
CreditRequestAssertions = Callable[
    [ResponseWrapper[CreateCreditResponseSchema]],
    ResponseAssertions[CreateCreditResponseSchema],
]
RepayAssertions = Callable[
    [ResponseWrapper[RepayCreditResponseSchema]],
    ResponseAssertions[RepayCreditResponseSchema],
]
