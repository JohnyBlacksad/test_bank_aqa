import random
from decimal import Decimal

from tests.registries.business_rules import (
    BankLimits,
    LimitRange,
)


class AmountGenerator:
    @staticmethod
    def _random_in_range(limits: LimitRange[Decimal]) -> Decimal:
        return Decimal(str(random.randint(int(limits.min), int(limits.max))))

    @classmethod
    def deposit_amount(cls) -> Decimal:
        return cls._random_in_range(BankLimits.DEPOSIT_AMOUNT)

    @classmethod
    def transfer_amount_within(cls, available: Decimal) -> Decimal:
        upper = min(BankLimits.TRANSFER_AMOUNT.max, available)
        lower = min(BankLimits.TRANSFER_AMOUNT.min, upper)
        return cls._random_in_range(LimitRange(min=lower, max=upper))

    @classmethod
    def transfer_amount_exceeding(cls, available: Decimal) -> Decimal:
        return min(BankLimits.TRANSFER_AMOUNT.max, available + 1)

    @classmethod
    def repayment_amount_within(cls, available: Decimal) -> Decimal:
        if available <= 0:
            raise ValueError("available balance must be positive")
        return cls._random_in_range(LimitRange(min=Decimal(1), max=available))

    @classmethod
    def credit_amount(cls) -> Decimal:
        return cls._random_in_range(BankLimits.CREDIT_AMOUNT)

    @classmethod
    def credit_term_months(cls) -> int:
        limits = BankLimits.CREDIT_TERM_MONTHS
        return random.randint(limits.min, limits.max)
