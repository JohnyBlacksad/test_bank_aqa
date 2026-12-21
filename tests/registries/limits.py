"""Ограничения предметной области банка."""

from dataclasses import dataclass
from decimal import Decimal
from typing import ClassVar


@dataclass(frozen=True, slots=True)
class LimitRange[LimitT]:
    """Неизменяемый диапазон значений.

    Attributes:
        min: Нижняя граница включительно.
        max: Верхняя граница включительно.
    """

    min: LimitT
    max: LimitT


class BankLimits:
    """Границы значений, которые принимает банк.

    Значения дублируют правила валидации на стороне API и используются
    генераторами данных и негативными проверками.

    Attributes:
        DEPOSIT_AMOUNT: Диапазон сумм пополнения счёта.
        TRANSFER_AMOUNT: Диапазон сумм перевода.
        CREDIT_AMOUNT: Диапазон сумм кредита.
        CREDIT_TERM_MONTHS: Диапазон сроков кредита в месяцах.
        USERNAME_LENGTH: Диапазон длины имени пользователя.
        PASSWORD_MIN_LENGTH: Минимальная длина пароля.
    """

    DEPOSIT_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("1000"), Decimal("9000"))
    TRANSFER_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("500"), Decimal("10000"))
    CREDIT_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("5000"), Decimal("15000"))
    CREDIT_TERM_MONTHS: ClassVar[LimitRange[int]] = LimitRange(1, 60)
    USERNAME_LENGTH: ClassVar[LimitRange[int]] = LimitRange(3, 15)
    PASSWORD_MIN_LENGTH: ClassVar[int] = 8
