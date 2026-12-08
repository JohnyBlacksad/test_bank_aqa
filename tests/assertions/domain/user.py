from typing import Self

import pytest

from api.domain.models.admin_schema import (
    CreateUserRequestSchema,
    CreateUserResponseSchema,
)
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
            object=self._user.id,
            expected_type=int, 
        )

        return self

    def matches_payload(self, payload: CreateUserRequestSchema) -> Self:
        self.models.match(
            msg="Created user matches request payload",
            actual=self._user,
            expected=payload,
        )

        return self
