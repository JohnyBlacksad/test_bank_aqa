"""Метки Allure `suite` для отчётов."""

from enum import StrEnum


class AllureSuite(StrEnum):
    """Метки уровня «набор тестов».

    Attributes:
        API: Тесты уровня API.
    """

    API = "API-тесты"
