from collections.abc import Generator
from contextlib import contextmanager
from typing import (
    Final, 
    NoReturn,
)

import allure
import pytest


class StepRunner:
    def __init__(self, subtests: pytest.Subtests):
        self._subtests = subtests

    @contextmanager
    def step(self, msg: str) -> Generator[None]:
        with self._subtests.test(msg=msg), allure.step(msg):
            yield

    def fail(self, msg: str) -> NoReturn:
        pytest.fail(msg)
