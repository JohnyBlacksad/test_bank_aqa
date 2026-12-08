import asyncio
from contextlib import contextmanager
import json
import time
from collections.abc import (
    Awaitable,
    Callable,
    Iterable,
    Sequence,
)
from functools import wraps
from typing import Generator, Iterator, TypedDict

import allure
import pytest
from pydantic import (
    BaseModel,
    JsonValue,
)


class FieldDiff(TypedDict):
    expected: JsonValue
    actual: JsonValue


class BaseAssertions:
    def __init__(self, subtests: pytest.Subtests):
        self._subtests = subtests

    @contextmanager
    def _step(self, msg: str) -> Generator[None]:
        with self._subtests.test(msg=msg), allure.step(msg):
            yield

    def equals(self, msg: str, actual: object, expected: object) -> None:
        with self._step(msg):
            if actual != expected:
                pytest.fail(f"{msg}\nExpected: {expected!r}\nActual: {actual!r}")

    def gt(self, msg: str, actual: int | float, min_value: int | float) -> None:
        with self._step(msg):
            if not (actual > min_value):
                pytest.fail(f"{msg}\nExpected > {min_value!r}, actual: {actual!r}")

    def is_true(self, msg: str, condition: bool) -> None:
        with self._step(msg):
            if not condition:
                pytest.fail(msg)

    def is_false(self, msg: str, conditions: bool) -> None:
        with self._step(msg):
            if conditions:
                pytest.fail(msg)

    def is_not_none(self, msg: str, actual: object) -> None:
        with self._step(msg):
            if actual is None:
                pytest.fail(f"{msg}\nExpected value, got None")

    def is_none(self, msg: str, actual: object) -> None:
        with self._step(msg):
            if actual is not None:
                pytest.fail(f"{msg}\nExpected None, got {actual!r}")

    def contains_text(self, msg: str, actual: str, expected_supstring: str) -> None:
        with self._step(msg):
            if expected_supstring not in actual:
                pytest.fail(f"{msg}\nSubstring {expected_supstring!r} not found in {actual!r}")

    def is_instance(self, msg: str, actual: object, expected_type: type[object]) -> None:
        with self._step(msg):
            if not isinstance(actual, expected_type):
                pytest.fail(f"{msg}\nExpected type {expected_type.__name__}, got {type(actual).__name__}")

    def subset[ElementT](
            self, 
            msg: str, 
            actual: Iterable[ElementT], 
            expected: Iterable[ElementT]
        ) -> None:

        with self._step(msg):
            diff = set(expected) - set(actual)
            if diff: 
                pytest.fail(f"{msg}\nElements not found: {diff!r}")

    def has_lenght(
            self, 
            msg: str, 
            items: Sequence[object],
            expected_len: int
        ) -> None:

        with self._step(msg):
            if len(items) != expected_len:
                pytest.fail(f"{msg}\nExpected length: {expected_len} "
                            f"actual: {len(items)}")

    def all_match[ElementT](
            self,
            msg: str,
            items: Sequence[ElementT],
            predicate: Callable[[ElementT], bool]
        ) -> None:

        with self._step(msg):
            failed = [item for item in items if not predicate(item)]
            if failed:
                pytest.fail(f"{msg}\nError for {len(failed)} in to {len(items)} elements: {failed!r}")

    @staticmethod
    def _build_dict_diff(
        actual: dict[str, JsonValue],
        expected: dict[str, JsonValue],
    ) -> dict[str, FieldDiff]:
        all_keys = actual.keys() | expected.keys()
        diff: dict[str, FieldDiff] = {}
        for key in sorted(all_keys):
            act_val = actual.get(key, "[MISSING]")
            exp_val = expected.get(key, "[MISSING]")
            if act_val != exp_val:
                diff[key] = FieldDiff(expected=exp_val, actual=act_val)
        return diff

    def models_match(
            self,
            msg: str,
            actual: BaseModel,
            expected: BaseModel,
            *,
            exclude: set[str] | None = None,
            only_common_fields: bool = True,
        ) -> None:

        with self._step(msg):
            exclude = exclude or set()
            actual_dict: dict[str, JsonValue] = actual.model_dump(mode='json', exclude=exclude)
            expected_dict: dict[str, JsonValue] = expected.model_dump(mode='json', exclude=exclude)

            if only_common_fields:
                actual_dict = {k: v for k,v in actual_dict.items() if k in expected_dict}

            if actual_dict != expected_dict:
                diff = self._build_dict_diff(actual_dict, expected_dict)
                allure.attach(
                    json.dumps(expected_dict, indent=2, ensure_ascii=False),
                    name="Expected JSON",
                    attachment_type=allure.attachment_type.JSON,
                )
                allure.attach(
                    json.dumps(actual_dict, indent=2, ensure_ascii=False),
                    name="Actual JSON",
                    attachment_type=allure.attachment_type.JSON,
                )
                allure.attach(
                    json.dumps(diff, indent=2, ensure_ascii=False),
                    name="Diff (expected vs actual)",
                    attachment_type=allure.attachment_type.JSON,
                )
                pytest.fail(f"{msg}\nFields error: {list(diff.keys())}")

    async def eventually[PolledT](
            self,
            msg: str,
            fetcher: Callable[[], Awaitable[PolledT]],
            predicate: Callable[[PolledT], bool],
            *,
            timeout: float = 5.0,
            interval: float = 0.2,
    ) -> PolledT:
        with self._step(f"{msg} (timeout={timeout}s)"):
            deadline = time.monotonic() + timeout
            last_result: PolledT | None = None
            last_exc: Exception | None = None

            while time.monotonic() < deadline:
                try:
                    last_result = await fetcher()
                    if predicate(last_result):
                        return last_result
                except Exception as exc:
                    last_exc = exc
                await asyncio.sleep(interval)

            details = (
                f"Last result: {last_result!r}"
                if last_result is not None
                else f"Last exception: {last_exc!r}"
            )

            pytest.fail(f"{msg} - not complited without {timeout}с.\n{details}")