from collections.abc import Sequence
from typing import Self

import pytest

from api.domain.models.admin_schema import (
    CreateUserRequestSchema,
    CreateUserResponseSchema,
    GetUsersResponseSchema,
    )
from api.domain.models.auth_schema import AuthUserResponseSchema
from api.registries.user_role_dto import UserRole
from tests.assertions.base_assertions import BaseAssertions
from tests.config import VerificationSettings


class UserAssertions(BaseAssertions):
    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
        user: CreateUserResponseSchema,
    ) -> None:
        super().__init__(subtests, settings)
        self._user = user

    def has_valid_id(self) -> Self:
        self.primitives.is_instance(
            msg="User ID is int",
            actual=self._user.id,
            expected_type=int,
        )

        return self

    def has_hashed_password(self, raw_password: str) -> Self:
        self.primitives.is_not_none(
            msg="Password field is present",
            actual=self._user.password,
        )
        self.primitives.gt(
            msg="Password hash is not empty",
            actual=len(self._user.password),
            min_value=0,
        )
        self.primitives.is_true(
            msg="Password is stored as hash (not plain txt)",
            condition=self._user.password != raw_password,
        )

        return self

    def matches_payload(self, payload: CreateUserRequestSchema) -> Self:
        self.models.match(
            msg="Created user matches request payload",
            actual=self._user,
            expected=payload,
            exclude={"password"},
        )

        return self


class UserListAssertions(BaseAssertions):
    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
        users: Sequence[GetUsersResponseSchema],
    ) -> None:
        super().__init__(subtests, settings)
        self._users = users

    def contains_users(self, expected_users: Sequence[CreateUserResponseSchema]) -> Self:
        actual_user_by_id = {user.id: user for user in self._users}
        expected_user_ids = {user.id: user  for user in expected_users}

        self.collections.subset(
            msg="All created user IDs are present in user list",
            actual=actual_user_by_id.keys(),
            expected=expected_user_ids,
        )

        for expected in expected_users:
            actual = actual_user_by_id.get(expected.id)
            if actual is not None:
                self.models.match(
                    msg=f"User data matches for id={expected.id}",
                    actual=actual,
                    expected=expected,
                    exclude={"password"}
                )

        return self


class AuthAssertions(BaseAssertions):
    def __init__(
            self,
            subtests: pytest.Subtests,
            settings: VerificationSettings,
            auth_response: AuthUserResponseSchema,
    ) -> None:
        super().__init__(subtests, settings)
        self._auth = auth_response

    def has_valid_token(self) -> Self:
        self.primitives.is_not_none(
            msg="Auth token is present",
            actual=self._auth.token
        )
        self.primitives.gt(
            msg="Auth token is not empty",
            actual=len(self._auth.token),
            min_value=0,
        )

        return self

    def has_user_identify(
            self,
            expected_username: str,
            expected_role: UserRole,
    ) -> Self:
        self.primitives.equals(
            msg=f"Authenticated username == {expected_username!r}",
            actual=self._auth.user.username,
            expected=expected_username,
        )
        self.primitives.equals(
            msg=f"Authenticated role == {expected_role!r}",
            actual=self._auth.user.role,
            expected=expected_role,
        )

        return self
