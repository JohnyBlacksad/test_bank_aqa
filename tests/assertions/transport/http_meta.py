from functools import cached_property
from typing import Self
from http import HTTPStatus

import pytest

from api.domain.models.transport_meta import HttpMetadata
from tests.assertions.base_assertions import BaseAssertions
from tests.assertions.transport.headers import HeadersAssertions
from tests.config import VerificationSettings


class HttpMetadataAssertions(BaseAssertions):
    def __init__(
            self, 
            subtests: pytest.Subtests, 
            settings: VerificationSettings,
            meta: HttpMetadata,
    ) -> None:
        super().__init__(subtests, settings)
        self._subtests = subtests
        self._meta = meta

    @cached_property
    def headers(self) -> HeadersAssertions:
        return HeadersAssertions(
            subtests=self._subtests,
            settings=self._settings,
            headers=self._meta.headers,
        )

    def has_status_code(self, expected_code: HTTPStatus) -> Self:
        self.primitives.equals(
            msg=f"HTTP status == {expected_code.value}",
            actual=self._meta.status_code,
            expected=expected_code,
        )
        return self