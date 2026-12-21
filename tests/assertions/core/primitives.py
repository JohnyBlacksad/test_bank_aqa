"""Проверки примитивных значений."""

from tests.assertions.core.runner import StepRunner
from tests.registries.assertion_template import PrimitiveFailureTemplate


class PrimitiveAssertions:
    """Проверки примитивов, каждая оформляется как шаг раннера.

    Все методы принимают текст шага первым аргументом и падят через
    `StepRunner.fail`, если условие не выполнено.
    """

    def __init__(self, runner: StepRunner) -> None:
        """Сохраняет раннер шагов.

        Args:
            runner: Раннер шагов проверок.
        """
        self._runner = runner

    def equals(self, msg: str, actual: object, expected: object) -> None:
        """Проверяет равенство значений.

        Args:
            msg: Название шага проверки.
            actual: Фактическое значение.
            expected: Ожидаемое значение.
        """
        with self._runner.step(msg):
            if actual != expected:
                self._runner.attach_comparison(expected, actual)
                self._runner.fail(PrimitiveFailureTemplate.NOT_EQUAL.format(msg=msg, expected=expected, actual=actual))

    def gt(self, msg: str, actual: int | float, min_value: int | float) -> None:
        """Проверяет строгое больше фактического значения.

        Args:
            msg: Название шага проверки.
            actual: Фактическое значение.
            min_value: Нижняя граница, исключительная.
        """
        with self._runner.step(msg):
            if not (actual > min_value):
                self._runner.attach_actual(actual)
                self._runner.fail(
                    PrimitiveFailureTemplate.NOT_GREATER_THAN.format(
                        msg=msg,
                        min_value=min_value,
                        actual=actual,
                    )
                )

    def ge(self, msg: str, actual: int | float, min_value: int | float) -> None:
        """Проверяет больше или равно фактического значения.

        Args:
            msg: Название шага проверки.
            actual: Фактическое значение.
            min_value: Нижняя граница, включительная.
        """
        with self._runner.step(msg):
            if not (actual >= min_value):
                self._runner.attach_actual(actual)
                self._runner.fail(
                    PrimitiveFailureTemplate.NOT_GREATER_OR_EQUAL.format(
                        msg=msg,
                        min_value=min_value,
                        actual=actual,
                    )
                )

    def le(self, msg: str, actual: int | float, max_value: int | float) -> None:
        """Проверяет меньше или равно фактического значения.

        Args:
            msg: Название шага проверки.
            actual: Фактическое значение.
            max_value: Верхняя граница, включительная.
        """
        with self._runner.step(msg):
            if not (actual <= max_value):
                self._runner.attach_actual(actual)
                self._runner.fail(
                    PrimitiveFailureTemplate.NOT_LESS_OR_EQUAL.format(
                        msg=msg,
                        max_value=max_value,
                        actual=actual,
                    )
                )

    def between(self, msg: str, actual: int | float, min_value: int | float, max_value: int | float) -> None:
        """Проверяет, что значение попадает в диапазон.

        Args:
            msg: Название шага проверки.
            actual: Фактическое значение.
            min_value: Нижняя граница, включительная.
            max_value: Верхняя граница, включительная.
        """
        with self._runner.step(msg):
            if not (min_value <= actual <= max_value):
                self._runner.attach_actual(actual)
                self._runner.fail(
                    PrimitiveFailureTemplate.NOT_IN_RANGE.format(
                        msg=msg,
                        min_value=min_value,
                        max_value=max_value,
                        actual=actual,
                    )
                )

    def is_true(self, msg: str, condition: bool) -> None:
        """Проверяет, что условие истинно.

        Args:
            msg: Название шага проверки.
            condition: Проверяемое условие.
        """
        with self._runner.step(msg):
            if not condition:
                self._runner.attach_actual(condition)
                self._runner.fail(msg)

    def is_false(self, msg: str, condition: bool) -> None:
        """Проверяет, что условие ложно.

        Args:
            msg: Название шага проверки.
            condition: Проверяемое условие.
        """
        with self._runner.step(msg):
            if condition:
                self._runner.attach_actual(condition)
                self._runner.fail(msg)

    def is_not_none(self, msg: str, actual: object) -> None:
        """Проверяет, что значение не `None`.

        Args:
            msg: Название шага проверки.
            actual: Проверяемое значение.
        """
        with self._runner.step(msg):
            if actual is None:
                self._runner.attach_actual(actual)
                self._runner.fail(PrimitiveFailureTemplate.EXPECTED_VALUE_GOT_NONE.format(msg=msg))

    def is_none(self, msg: str, actual: object) -> None:
        """Проверяет, что значение равно `None`.

        Args:
            msg: Название шага проверки.
            actual: Проверяемое значение.
        """
        with self._runner.step(msg):
            if actual is not None:
                self._runner.attach_actual(actual)
                self._runner.fail(
                    PrimitiveFailureTemplate.EXPECTED_NONE_GOT_VALUE.format(
                        msg=msg,
                        actual=actual,
                    )
                )

    def contains_text(self, msg: str, actual: str, expected_substring: str) -> None:
        """Проверяет вхождение подстроки в текст.

        Args:
            msg: Название шага проверки.
            actual: Исходный текст.
            expected_substring: Ожидаемая подстрока.
        """
        with self._runner.step(msg):
            if expected_substring not in actual:
                self._runner.attach_comparison(expected_substring, actual)
                self._runner.fail(
                    PrimitiveFailureTemplate.SUBSTRING_NOT_FOUND.format(
                        msg=msg,
                        substring=expected_substring,
                        actual=actual,
                    )
                )

    def is_instance(self, msg: str, actual: object, expected_type: type[object]) -> None:
        """Проверяет тип значения.

        Args:
            msg: Название шага проверки.
            actual: Проверяемое значение.
            expected_type: Ожидаемый тип.
        """
        with self._runner.step(msg):
            if not isinstance(actual, expected_type):
                self._runner.attach_actual(type(actual).__name__)
                self._runner.fail(
                    PrimitiveFailureTemplate.WRONG_TYPE.format(
                        msg=msg,
                        expected_type=expected_type.__name__,
                        actual_type=type(actual).__name__,
                    )
                )
