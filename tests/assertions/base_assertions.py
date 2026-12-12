from functools import cached_property

import pytest

from tests.assertions.core.collections import CollectionAssertions
from tests.assertions.core.models import ModelAssertions
from tests.assertions.core.polling import PollingAssertions
from tests.assertions.core.primitives import PrimitiveAssertions
from tests.assertions.core.runner import StepRunner
from tests.config import VerificationSettings


class BaseAssertions:
    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
    ) -> None:
        self._subtests = subtests
        self._runner = StepRunner(subtests)
        self._settings = settings

    @property
    def subtests(self) -> pytest.Subtests:
        return self._subtests

    @property
    def settings(self) -> VerificationSettings:
        return self._settings

    @property
    def runner(self) -> StepRunner:
        return self._runner

    @cached_property
    def primitives(self) -> PrimitiveAssertions:
        return PrimitiveAssertions(self._runner)

    @cached_property
    def collections(self) -> CollectionAssertions:
        return CollectionAssertions(self._runner)

    @cached_property
    def models(self) -> ModelAssertions:
        return ModelAssertions(self._runner)

    @cached_property
    def polling(self) -> PollingAssertions:
        return PollingAssertions(self._runner, self._settings)
