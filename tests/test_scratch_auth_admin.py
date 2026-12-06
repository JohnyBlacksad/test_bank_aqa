
import httpx


class TestApi:

    def test_delete_all_users(self):
        payload_admin = {                           # TODO Вынести в domain / infra. Это входная модель данных auth
            "username" : "admin",                   # Самого админа API вынести в env
            "password" : "123456",
        }

        response_admin = httpx.post(
            url="http://localhost:4111/api/auth/token/login",
            json=payload_admin,
        ).json()

        token = response_admin.get("token", None)

        response = httpx.delete(
            url="http://localhost:4111/api/admin/users",
            headers={'Authorization': f"Bearer {token}"}
        )

        print(response.json())
        assert response.status_code == 200

    def test_delete_user_by_id(self) -> None:
        payload_admin = {                           # TODO Вынести в domain / infra. Это входная модель данных auth
            "username" : "admin",                   # Самого админа API вынести в env
            "password" : "123456",
        }

        response_admin = httpx.post(
            url="http://localhost:4111/api/auth/token/login",
            json=payload_admin,
        ).json()

        token = response_admin.get("token", None)

        payload_user = {
            "username" : "Max2",
            "password" : "Pas!sw0rd",
            "role" : "ROLE_USER",
        }

        response_user = httpx.post(
            url="http://localhost:4111/api/admin/create",
            headers={'Authorization': f"Bearer {token}"},
            json=payload_user
        )

        user_id = response_user.json().get('id')

        response_delet = httpx.delete(
            url=f"http://localhost:4111/api/admin/users/{user_id}",
            headers={'Authorization': f"Bearer {token}"},
        )

        print(response_delet.json())
        assert response_delet.status_code == 200
