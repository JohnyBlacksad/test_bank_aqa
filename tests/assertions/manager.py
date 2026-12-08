import pytest

from api.domain.models.response_wrapper import ResponseWrapper
from tests.assertions.transport.response import ResponseAssertions
from tests.config import VerificationSettings


class AssertManager:
    def __init__(
            self,
            subtests: pytest.Subtests,
            settings: VerificationSettings,
    ) -> None:
        self._subtests = subtests
        self._settings = settings

    def response[PayloadT](
            self,
            wrapper: ResponseWrapper[PayloadT],
    ) -> ResponseAssertions[PayloadT]:
        return ResponseAssertions(
            subtests=self._subtests,
            settings=self._settings,
            wrapper=wrapper,
        )