
import httpx


class TestApi:
    def test_admin_auth(self) -> None:
        payload = {                         # TODO Вынести в domain / infra. Это модель входная данных auth
            "username" : "admin",           # Самого админа API вынести в env
            "password" : "123456",
        }

        request = httpx.post(
            url="http://localhost:4111/api/auth/token/login",
            json=payload,
        )

        assert request.status_code == 200, f"Статус код отличается:\nstatus_code={request.status_code}"

        request_body = request.json()
        token = request_body.get("token", None)
        user_data = request_body.get("user", None)

        assert token is not None, "Токен не пришел"
        assert user_data.get("username", None) == 'admin', "Имя не совпадает с реквестом"
        assert user_data.get("role", None) == "ROLE_ADMIN", "Роль не совпадает с реквестом"


    def test_create_user(self) -> None:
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

        assert response_user.status_code == 200

        response_user_body = response_user.json()

        assert isinstance(response_user_body.get('id'), int)
        assert response_user_body.get('username') == payload_user.get('username')
        assert response_user_body.get('password') is not None
        assert response_user_body.get('role') == payload_user.get('role')


    def test_admin_get_users(self):
        payload_admin = {                           # TODO Вынести в domain / infra. Это входная модель данных auth
            "username" : "admin",                   # Самого админа API вынести в env
            "password" : "123456",
        }

        response_admin = httpx.post(
            url="http://localhost:4111/api/auth/token/login",
            json=payload_admin,
        ).json()

        token = response_admin.get("token", None)

        response = httpx.get(
            url='http://localhost:4111/api/admin/users',
            headers={'Authorization': f"Bearer {token}"}
        )

        assert response.status_code == 200
        print(response.json())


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
