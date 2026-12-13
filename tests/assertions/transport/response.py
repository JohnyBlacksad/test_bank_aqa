from typing import Self

import pytest

from api.domain.models.response_wrapper import ResponseWrapper
from api.domain.models.transport_meta import HttpMetadata
from tests.assertions.base_assertions import BaseAssertions
from tests.assertions.transport.http_meta import HttpMetadataAssertions
from tests.config import VerificationSettings
from tests.registries.errors.base import BankError


class ResponseAssertions[PayloadT](BaseAssertions):
    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
        wrapper: ResponseWrapper[PayloadT],
    ) -> None:
        super().__init__(subtests, settings)
        self._subtests = subtests
        self._wrapper = wrapper

    def is_succeeded(self) -> Self:
        self.primitives.is_true(
            msg="Response is_success == True",
            condition=self._wrapper.is_success,
        )
        self.primitives.is_not_none(msg="Response data is present", actual=self._wrapper.data)

        return self

    def is_failed(self) -> Self:
        self.primitives.is_false(
            msg="Reponse is_success == False",
            condition=self._wrapper.is_success,
        )
        self.primitives.is_none(
            msg="Response data is None",
            actual=self._wrapper.data,
        )
        return self

    def has_error_message(self, expected_substring: str) -> Self:
        self.primitives.is_not_none(
            msg="Response error_message is present",
            actual=self._wrapper.error_message,
        )
        if self._wrapper.error_message is not None:
            self.primitives.contains_text(
                msg=f"Response error_message {expected_substring!r}",
                actual=self._wrapper.error_message,
                expected_substring=expected_substring,
            )

        return self

    def has_error(self, error: BankError, *, message: str | None = None) -> Self:
        self.is_failed()
        self.has_error_message(message if message is not None else error)
        self.as_http().has_status_code(error.status)

        return self

    def as_http(self) -> HttpMetadataAssertions:
        self.primitives.is_instance(
            msg="Transport metadata is HttpMetadata",
            actual=self._wrapper.metadata,
            expected_type=HttpMetadata,
        )
        if not isinstance(self._wrapper.metadata, HttpMetadata):
            self.runner.fail(f"Expected HttpMetadata, got {type(self._wrapper.metadata).__name__}")

        return HttpMetadataAssertions(
            subtests=self._subtests,
            settings=self._settings,
            meta=self._wrapper.metadata,
        )
