import pytest
from dishka import (
    Provider,
    Scope,
    from_context,
    provide,
)

from tests.assertions.manager import AssertManager
from tests.config import VerificationSettings


class VerificationProvider(Provider):
    @provide(scope=Scope.APP)
    def get_verification_settings(self) -> VerificationSettings:
        return VerificationSettings()

    subtests = from_context(provides=pytest.Subtests, scope=Scope.REQUEST)
    assert_manager = provide(AssertManager, scope=Scope.REQUEST)
