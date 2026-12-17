"""Проверки операций администратора."""

from collections.abc import Sequence

from api.domain.models.admin_schema import (
    CreateUserRequestSchema,
    CreateUserResponseSchema,
    DeleteAllUserResponseSchema,
    DeleteUserByIdResponseSchema,
    GetUsersResponseSchema,
)
from tests.assertions.base_assertions import BaseAssertions


class AdminAssertions(BaseAssertions):
    """Проверки ответов администраторских операций."""

    def user_created(
        self,
        actual: CreateUserResponseSchema,
        expected_payload: CreateUserRequestSchema,
    ) -> None:
        """Проверяет создание пользователя.

        Поле `password` исключается из сравнения моделей, а затем отдельно
        проверяется, что оно непустое и не совпадает с открытым паролем запроса.

        Args:
            actual: Ответ создания пользователя.
            expected_payload: Запрос на создание пользователя.
        """
        self.primitives.is_instance(msg="ID пользователя — целое число", actual=actual.id, expected_type=int)
        self.primitives.gt(msg="ID пользователя > 0", actual=actual.id, min_value=0)
        self.models.match(
            msg="Созданный пользователь совпадает с запросом",
            actual=actual,
            expected=expected_payload,
            exclude={"password"},
        )
        self.primitives.is_not_none(msg="Поле пароля присутствует", actual=actual.password)
        self.primitives.gt(msg="Хэш пароля не пустой", actual=len(actual.password), min_value=0)
        self.primitives.is_true(
            msg="Пароль хранится как хэш (не открытым текстом)",
            condition=actual.password != expected_payload.password,
        )

    def users_list_contains(
        self,
        actual_users: Sequence[GetUsersResponseSchema],
        expected_users: Sequence[CreateUserResponseSchema],
    ) -> None:
        """Проверяет, что список пользователей содержит созданных.

        Идентификаторы сравниваются как множество, а данные совпадающих
        пользователей — по полям без `password`.

        Args:
            actual_users: Фактический список пользователей.
            expected_users: Пользователи, которые обязаны присутствовать.
        """
        actual_by_id = {user.id: user for user in actual_users}
        expected_ids = {user.id for user in expected_users}

        self.collections.subset(
            msg="Все созданные ID пользователей присутствуют в списке",
            actual=actual_by_id.keys(),
            expected=expected_ids,
        )

        for expected in expected_users:
            actual = actual_by_id.get(expected.id)
            if actual is not None:
                self.models.match(
                    msg=f"Данные пользователя совпадают для id={expected.id}",
                    actual=actual,
                    expected=expected,
                    exclude={"password"},
                )

    def users_list_not_contains(
        self,
        actual_users: Sequence[GetUsersResponseSchema],
        deleted_user_id: int,
    ) -> None:
        """Проверяет отсутствие удалённого пользователя в списке.

        Args:
            actual_users: Фактический список пользователей.
            deleted_user_id: Идентификатор удалённого пользователя.
        """
        actual_ids = {user.id for user in actual_users}
        self.collections.not_contains_item(
            msg=f"Удалённый пользователь id={deleted_user_id} отсутствует в списке",
            collection=actual_ids,
            item=deleted_user_id,
        )

    def users_list_excludes(
        self,
        actual_users: Sequence[GetUsersResponseSchema],
        excluded_ids: Sequence[int],
    ) -> None:
        """Проверяет, что ни один из исключённых пользователей не остался в списке.

        Args:
            actual_users: Фактический список пользователей.
            excluded_ids: Идентификаторы пользователей, которых быть не должно.
        """
        actual_ids = {user.id for user in actual_users}
        for user_id in excluded_ids:
            self.collections.not_contains_item(
                msg=f"Пользователь id={user_id} отсутствует после массового удаления",
                collection=actual_ids,
                item=user_id,
            )

    def user_deleted(self, response: DeleteUserByIdResponseSchema) -> None:
        """Проверяет ответ на удаление пользователя по идентификатору.

        Args:
            response: Ответ удаления пользователя.
        """
        self.primitives.is_not_none(msg="Сообщение удаления присутствует", actual=response.message)
        self.primitives.gt(msg="Сообщение удаления не пустое", actual=len(response.message), min_value=0)

    def users_all_deleted(self, actual: DeleteAllUserResponseSchema) -> None:
        """Проверяет ответ на удаление всех пользователей.

        Args:
            actual: Ответ массового удаления.
        """
        self.primitives.is_not_none(msg="Сообщение удаления присутствует", actual=actual.message)
        self.primitives.gt(msg="Количество удалённых > 0", actual=actual.deleted_count, min_value=0)
