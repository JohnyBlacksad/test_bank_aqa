from dishka import (
    AsyncContainer,
    make_async_container,
)

from di_container.api_provider import ApiProvider
from tests.di_container.verification_provider import VerificationProvider


def build_test_container() -> AsyncContainer:
    return make_async_container(
        ApiProvider(),
        VerificationProvider(),
    )
