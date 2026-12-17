"""Проверки авторизации и роли пользователя."""

from functools import cached_property

from api.domain.models.auth_schema import AuthUserResponseSchema
from api.registries.user_role_dto import UserRole
from tests.assertions.base_assertions import BaseAssertions


class _UserAuthAssertions(BaseAssertions):
    """Внутренние проверки результата авторизации."""

    def authenticated(
        self,
        actual: AuthUserResponseSchema,
        expected_username: str,
        expected_role: UserRole,
    ) -> None:
        """Проверяет токен, имя пользователя и роль в ответе авторизации.

        Args:
            actual: Ответ авторизации.
            expected_username: Ожидаемое имя пользователя.
            expected_role: Ожидаемая роль пользователя.
        """
        self.primitives.is_not_none(msg="Токен авторизации присутствует", actual=actual.token)
        self.primitives.gt(msg="Токен авторизации не пустой", actual=len(actual.token), min_value=0)
        self.primitives.equals(
            msg=f"Имя аутентифицированного пользователя == {expected_username!r}",
            actual=actual.user.username,
            expected=expected_username,
        )
        self.primitives.equals(
            msg=f"Роль аутентифицированного пользователя == {expected_role!r}",
            actual=actual.user.role,
            expected=expected_role,
        )


class UserAssertions(BaseAssertions):
    """Группы проверок пользователя."""

    @cached_property
    def auth(self) -> _UserAuthAssertions:
        """Проверки авторизации пользователя."""
        return _UserAuthAssertions(self._subtests, self._settings)
