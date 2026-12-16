"""Типы тестов: нарушения ожиданий, состояния и типы проверок."""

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
    """Ожидаемое нарушение: значение и соответствующая ему ошибка банка.

    Attributes:
        value: Проверяемое значение.
        error: Ожидаемая ошибка банка.
        message: Ожидаемое сообщение об ошибке; `None` — сообщение не проверяется.
    """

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

type ResponseCheck[PayloadT] = Callable[[ResponseWrapper[PayloadT]], ResponseAssertions[PayloadT]]


AuthAssertions = ResponseCheck[AuthUserResponseSchema]
CreateAccountAssertions = ResponseCheck[CreateAccountResponseSchema]
DepositAssertions = ResponseCheck[AccountDepositResponseSchema]
TransferAssertions = ResponseCheck[AccountTransferResponseSchema]
UserListAssertions = ResponseCheck[list[GetUsersResponseSchema]]
CreateUserAssertions = ResponseCheck[CreateUserResponseSchema]
CreditRequestAssertions = ResponseCheck[CreateCreditResponseSchema]
RepayAssertions = ResponseCheck[RepayCreditResponseSchema]
