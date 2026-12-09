import httpx


class TestAccountsStratch:
    def test_create_account(self):
        payload_admin = {
            "username": "admin",
            "password": "123456",
        }

        payload_user = {
            "username": "Max3",
            "password": "Pas!sw0rd",
            "role": "ROLE_USER",
        }

        response_admin = httpx.post(
            url="http://localhost:4111/api/auth/token/login",
            json=payload_admin,
        )

        token = response_admin.json().get("token")

        httpx.post(
            url="http://localhost:4111/api/admin/create",
            headers={"Authorization": f"Bearer {token}"},
            json=payload_user,
        )

        response_auth_user = httpx.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": payload_user.get("username"),
                "password": payload_user.get("password"),
            },
        )

        user_token = response_auth_user.json().get("token")

        response_create_account = httpx.post(
            url="http://localhost:4111/api/account/create",
            headers={"Authorization": f"Bearer {user_token}"},
        )

        print(response_create_account.json())
        assert response_create_account.status_code == 201

        httpx.delete(
            url="http://localhost:4111/api/admin/users",
            headers={"Authorization": f"Bearer {token}"},
        )

    def test_deposit_account(self):
        payload_admin = {
            "username": "admin",
            "password": "123456",
        }

        payload_user = {
            "username": "Max4",
            "password": "Pas!sw0rd",
            "role": "ROLE_USER",
        }

        response_admin = httpx.post(
            url="http://localhost:4111/api/auth/token/login",
            json=payload_admin,
        )

        token = response_admin.json().get("token")

        httpx.post(
            url="http://localhost:4111/api/admin/create",
            headers={"Authorization": f"Bearer {token}"},
            json=payload_user,
        )

        response_auth_user = httpx.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": payload_user.get("username"),
                "password": payload_user.get("password"),
            },
        )

        user_token = response_auth_user.json().get("token")

        response_create_account = httpx.post(
            url="http://localhost:4111/api/account/create",
            headers={"Authorization": f"Bearer {user_token}"},
        )

        account_id = response_create_account.json().get("id")

        payload_deposit_account = {
            "accountId": account_id,
            "amount": 8999.2,
        }

        response_deposit_account = httpx.post(
            url="http://localhost:4111/api/account/deposit",
            headers={"Authorization": f"Bearer {user_token}"},
            json=payload_deposit_account,
        )

        print(response_deposit_account.json())
        assert response_deposit_account.status_code == 200

        httpx.delete(
            url="http://localhost:4111/api/admin/users",
            headers={"Authorization": f"Bearer {token}"},
        )
