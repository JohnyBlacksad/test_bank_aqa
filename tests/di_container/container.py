"""DI-контейнер тестов."""

from dishka import (
    AsyncContainer,
    make_async_container,
)

from di_container.api_provider import (
    ADMIN_COMPONENT,
    USER_COMPONENT,
    AdminProvider,
    CommonProvider,
    UserProvider,
)
from tests.di_container.verification_provider import VerificationProvider


def build_test_container() -> AsyncContainer:
    """Собирает асинхронный контейнер для тестов.

    Включает провайдеры приложения и провайдер проверок; админ- и
    пользовательский компоненты регистрируются под разными именами, чтобы
    фасады не пересекались.

    Returns:
        AsyncContainer: Готовый контейнер зависимостей.
    """
    return make_async_container(
        CommonProvider(),
        AdminProvider(component=ADMIN_COMPONENT),
        UserProvider(component=USER_COMPONENT),
        VerificationProvider(),
    )
