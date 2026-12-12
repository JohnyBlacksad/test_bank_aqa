import pytest
from dishka import (
    Provider,
    Scope,
    from_context,
    provide,
)

from tests.assertions.base_assertions import BaseAssertions
from tests.assertions.domain.admin_assertions import AdminAssertions
from tests.assertions.domain.user_assertions import UserAssertions
from tests.config import VerificationSettings


class VerificationProvider(Provider):
    @provide(scope=Scope.APP)
    def get_verification_settings(self) -> VerificationSettings:
        return VerificationSettings()

    subtests = from_context(provides=pytest.Subtests, scope=Scope.REQUEST)
    base_assertions = provide(BaseAssertions, scope=Scope.REQUEST)
    admin_assertions = provide(AdminAssertions, scope=Scope.REQUEST)
    user_assertions = provide(UserAssertions, scope=Scope.REQUEST)