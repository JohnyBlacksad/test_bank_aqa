"""Генераторы сумм операций в границах лимитов банка."""

import random
from decimal import Decimal

from tests.registries.limits import (
    BankLimits,
    LimitRange,
)


class AmountGenerator:
    """Генерирует суммы операций внутри лимитов `BankLimits`.

    Все суммы — целые `Decimal`, чтобы не зависеть от REPRESENTATION точности
    при сравнении с ответами API.
    """

    @staticmethod
    def _random_in_range(limits: LimitRange[Decimal]) -> Decimal:
        """Случайная целая сумма в диапазоне.

        Args:
            limits: Диапазон границ суммы.

        Returns:
            Decimal: Случайная сумма от `min` до `max` включительно.
        """
        return Decimal(str(random.randint(int(limits.min), int(limits.max))))

    @classmethod
    def deposit_amount(cls) -> Decimal:
        """Случайная сумма пополнения в пределах лимита.

        Returns:
            Decimal: Сумма пополнения.
        """
        return cls._random_in_range(BankLimits.DEPOSIT_AMOUNT)

    @classmethod
    def transfer_amount_within(cls, available: Decimal) -> Decimal:
        """Случайная сумма перевода, не превышающая доступный баланс.

        Если баланса меньше минимального лимита перевода, диапазон сжимается
        до доступной суммы, чтобы сумма оставалась допустимой.

        Args:
            available: Доступный баланс счёта.

        Returns:
            Decimal: Сумма перевода в пределах баланса и лимита.
        """
        upper = min(BankLimits.TRANSFER_AMOUNT.max, available)
        lower = min(BankLimits.TRANSFER_AMOUNT.min, upper)
        return cls._random_in_range(LimitRange(min=lower, max=upper))

    @classmethod
    def transfer_amount_exceeding(cls, available: Decimal) -> Decimal:
        """Сумма перевода больше доступного баланса.

        Если превышение выходит за верхний лимит перевода, возвращается
        лимит — ответ API при этом может отличаться от «недостаточно средств».

        Args:
            available: Доступный баланс счёта.

        Returns:
            Decimal: Сумма перевода, гарантированно превышающая баланс.
        """
        return min(BankLimits.TRANSFER_AMOUNT.max, available + 1)

    @classmethod
    def repayment_amount_within(cls, available: Decimal) -> Decimal:
        """Случайная сумма погашения не больше доступной.

        Args:
            available: Сумма задолженности или доступный баланс.

        Returns:
            Decimal: Сумма погашения от 1 до `available`.

        Raises:
            ValueError: Если `available` не больше нуля.
        """
        if available <= 0:
            raise ValueError("available balance must be positive")
        return cls._random_in_range(LimitRange(min=Decimal(1), max=available))

    @classmethod
    def credit_amount(cls) -> Decimal:
        """Случайная сумма кредита в пределах лимита.

        Returns:
            Decimal: Сумма кредита.
        """
        return cls._random_in_range(BankLimits.CREDIT_AMOUNT)

    @classmethod
    def credit_term_months(cls) -> int:
        """Случайный срок кредита в месяцах.

        Returns:
            int: Срок кредита в пределах лимита.
        """
        limits = BankLimits.CREDIT_TERM_MONTHS
        return random.randint(limits.min, limits.max)
