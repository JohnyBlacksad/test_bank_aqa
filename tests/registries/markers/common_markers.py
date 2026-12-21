"""Общие маркеры тестов."""

from enum import unique

from tests.registries.markers.base import BaseMarkerEnum


@unique
class TestMarker(BaseMarkerEnum):
    """Маркеры тестов: уровень, скорость и предметная область."""

    BUSINESS = ("business", "Сквозные бизнес-сценарии (strict=True)")
    CONTRACT = ("contract", "Контрактные проверки протокола транспорта")
    SMOKE = ("smoke", "Критически важный функционал")
    REGRESS = ("regress", "Полный регрессионный набор (позитив / негатив сценарии)")
    FAST = ("fast", "Быстрые тесты без поллинга и массовой генерации")
    SLOW = ("slow", "Медленные тесты (поллинг, массовые операции)")
    ADMIN = ("admin", "Управление пользователями (ADMIN ENDPOINTS)")
    AUTH = ("auth", "Аутентификация и авторизация (AUTH ENDPOINTS)")
    ACCOUNTS = ("accounts", "Банковские счета, пополнения и переводы (ACCOUNTS ENDPOINTS)")
    CREDIT = ("credit", "Кредитование и погашение (CREDIT ENDPOINTS)")
    DESTRUCTIVE = ("destructive", "Мутирует глобальное состояние БД, требует изолированного прогона")
