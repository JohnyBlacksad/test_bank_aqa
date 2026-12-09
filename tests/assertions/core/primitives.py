from tests.assertions.core.runner import StepRunner
from tests.registries.assertion_template import PrimitiveFailureTemplate


class PrimitiveAssertions:
    def __init__(self, runner: StepRunner) -> None:
        self._runner = runner

    def equals(self, msg: str, actual: object, expected: object) -> None:
        with self._runner.step(msg):
            if actual != expected:
                self._runner.fail(PrimitiveFailureTemplate.NOT_EQUAL.format(msg=msg, expected=expected, actual=actual))

    def gt(self, msg: str, actual: int | float, min_value: int | float) -> None:
        with self._runner.step(msg):
            if not (actual > min_value):
                self._runner.fail(
                    PrimitiveFailureTemplate.NOT_GREATER_THAN.format(
                        msg=msg,
                        min_value=min_value,
                        actual=actual,
                    )
                )

    def ge(self, msg: str, actual: int | float, min_value: int | float) -> None:
        with self._runner.step(msg):
            if not (actual >= min_value):
                self._runner.fail(
                    PrimitiveFailureTemplate.NOT_GREATER_OR_EQUAL.format(
                        msg=msg,
                        min_value=min_value,
                        actual=actual,
                    )
                )

    def le(self, msg: str, actual: int | float, max_value: int | float) -> None:
        with self._runner.step(msg):
            if not (actual <= max_value):
                self._runner.fail(
                    PrimitiveFailureTemplate.NOT_LESS_OR_EQUAL.format(
                        msg=msg,
                        max_value=max_value,
                        actual=actual,
                    )
                )

    def between(self, msg: str, actual: int | float, min_value: int | float, max_value: int | float) -> None:
        with self._runner.step(msg):
            if not (min_value <= actual <= max_value):
                self._runner.fail(
                    PrimitiveFailureTemplate.NOT_IN_RANGE.format(
                        msg=msg,
                        min_value=min_value,
                        max_value=max_value,
                        actual=actual,
                    )
                )

    def is_true(self, msg: str, condition: bool) -> None:
        with self._runner.step(msg):
            if not condition:
                self._runner.fail(msg)

    def is_false(self, msg: str, condition: bool) -> None:
        with self._runner.step(msg):
            if condition:
                self._runner.fail(msg)

    def is_not_none(self, msg: str, actual: object) -> None:
        with self._runner.step(msg):
            if actual is None:
                self._runner.fail(PrimitiveFailureTemplate.EXPECTED_VALUE_GOT_NONE.format(msg=msg))

    def is_none(self, msg: str, actual: object) -> None:
        with self._runner.step(msg):
            if actual is not None:
                self._runner.fail(
                    PrimitiveFailureTemplate.EXPECTED_NONE_GOT_VALUE.format(
                        msg=msg,
                        actual=actual,
                    )
                )

    def contains_text(self, msg: str, actual: str, expected_substring: str) -> None:
        with self._runner.step(msg):
            if expected_substring not in actual:
                self._runner.fail(
                    PrimitiveFailureTemplate.SUBSTRING_NOT_FOUND.format(
                        msg=msg,
                        substring=expected_substring,
                        actual=actual,
                    )
                )

    def is_instance(self, msg: str, actual: object, expected_type: type[object]) -> None:
        with self._runner.step(msg):
            if not isinstance(actual, expected_type):
                self._runner.fail(
                    PrimitiveFailureTemplate.WRONG_TYPE.format(
                        msg=msg,
                        expected_type=expected_type.__name__,
                        actual_type=type(actual).__name__,
                    )
                )
