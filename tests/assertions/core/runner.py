from collections.abc import Generator
from contextlib import contextmanager
from typing import NoReturn

import allure
import pytest

from tests.errors.verification_error import VerificationError


class StepRunner:
    def __init__(self, subtests: pytest.Subtests):
        self._subtests = subtests

    @contextmanager
    def step(self, msg: str) -> Generator[None]:
        with self._subtests.test(msg=msg), allure.step(msg):
            yield

    def fail(self, msg: str) -> NoReturn:
        raise VerificationError(msg, operation="ASSERTION STEP")
