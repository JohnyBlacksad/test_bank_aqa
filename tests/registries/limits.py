from dataclasses import dataclass
from decimal import Decimal
from typing import ClassVar


@dataclass(frozen=True, slots=True)
class LimitRange[LimitT]:
    min: LimitT
    max: LimitT


class BankLimits:
    DEPOSIT_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("1000"), Decimal("9000"))
    TRANSFER_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("500"), Decimal("10000"))
    CREDIT_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("5000"), Decimal("15000"))
    CREDIT_TERM_MONTHS: ClassVar[LimitRange[int]] = LimitRange(1, 60)
    USERNAME_LENGTH: ClassVar[LimitRange[int]] = LimitRange(3, 15)
    PASSWORD_MIN_LENGTH: ClassVar[int] = 8
