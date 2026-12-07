import pytest

from api.application.admin_facade import AdminFacade
from api.domain.models.admin_schema import CreateUserRequestSchema, CreateUserResponseSchema


class TestAdmin:

    @pytest.mark.asyncio
    async def test_create_user_successful(
        self,
        subtests: pytest.Subtests,
        admin_facade: AdminFacade,
        user_payload: CreateUserRequestSchema,
        cleanup_users: list[int],
    ) -> None:
        payload = user_payload

        raw_response = await admin_facade.create_user(request=payload, strict=False)

        assert raw_response.is_success, f"Ожидался успешный ответ, получено: {raw_response}"

        response_data = raw_response.unwrap()
        cleanup_users.append(response_data.id)

        with subtests.test(msg="Проверка корректности ID"):
            assert isinstance(response_data.id, int)
            assert response_data.id > 0

        with subtests.test(msg="Проверка соответствия username"):
            assert response_data.username == payload.username

        with subtests.test(msg="Проверка соответствия role"):
            assert response_data.role == payload.role

        with subtests.test(msg="Проверка наличия password"):
            assert response_data.password is not None

    @pytest.mark.asyncio
    async def test_get_user_list_succesfull(
        self,
        admin_facade: AdminFacade,
        subtests: pytest.Subtests,
        create_user_with_list: list[CreateUserResponseSchema],
        ) -> None:

        created_user = create_user_with_list

        raw_response = await admin_facade.get_users(strict=False)

        assert raw_response.is_success

        response_data = raw_response.unwrap()
        actual_by_id = {user.id: user for user in response_data}

        with subtests.test(msg="1. Проверка что все созданные ID присуствуют в списке"):
            assert {u.id for u in created_user}.issubset(actual_by_id.keys())

        for expected in created_user:
            actual = actual_by_id[expected.id]
            with subtests.test(msg=f"Проверка поля 'username' id={expected.id}: {expected.username}"):
                assert actual.username == expected.username

            with subtests.test(msg=f"Проверка поля 'role' id={expected.id}: {expected.role}"):
                assert actual.role == expected.role
