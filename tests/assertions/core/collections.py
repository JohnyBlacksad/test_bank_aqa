"""Проверки коллекций."""

from collections.abc import (
    Callable,
    Iterable,
    Sequence,
)

from tests.assertions.core.attachments import build_missing_diff
from tests.assertions.core.runner import StepRunner
from tests.registries.assertion_template import CollectionFailureTemplate


class CollectionAssertions:
    """Проверки коллекций, каждая оформляется как шаг раннера."""

    def __init__(self, runner: StepRunner):
        """Сохраняет раннер шагов.

        Args:
            runner: Раннер шагов проверок.
        """
        self._runner = runner

    def subset[ElementT](self, msg: str, actual: Iterable[ElementT], expected: Iterable[ElementT]) -> None:
        """Проверяет, что ожидаемые элементы входят в фактические.

        Порядок не важен, дубликаты игнорируются: сравниваются множества.

        Args:
            msg: Название шага проверки.
            actual: Фактические элементы.
            expected: Элементы, которые обязательно должны присутствовать.
        """
        with self._runner.step(msg):
            diff = set(expected) - set(actual)
            if diff:
                self._runner.attach_comparison(
                    list(expected),
                    list(actual),
                    diff=build_missing_diff(diff),
                )
                self._runner.fail(
                    CollectionFailureTemplate.SUBSET_MISSING.format(
                        msg=msg,
                        diff=diff,
                    )
                )

    def has_length(self, msg: str, items: Sequence[object], expected_len: int) -> None:
        """Проверяет длину коллекции.

        Args:
            msg: Название шага проверки.
            items: Проверяемая коллекция.
            expected_len: Ожидаемое количество элементов.
        """
        with self._runner.step(msg):
            actual_len = len(items)
            if len(items) != expected_len:
                self._runner.attach_comparison(expected_len, actual_len)
                self._runner.fail(
                    CollectionFailureTemplate.WRONG_LENGTH.format(
                        msg=msg,
                        expected_len=expected_len,
                        actual_len=actual_len,
                    )
                )

    def all_match[ElementT](self, msg: str, items: Sequence[ElementT], predicate: Callable[[ElementT], bool]) -> None:
        """Проверяет, что предикат истинен для каждого элемента.

        Args:
            msg: Название шага проверки.
            items: Проверяемая коллекция.
            predicate: Условие, которому должен соответствовать каждый элемент.
        """
        with self._runner.step(msg):
            failed = [item for item in items if not predicate(item)]
            if failed:
                self._runner.attach_actual(failed)
                self._runner.fail(
                    CollectionFailureTemplate.PREDICATE_FAILED.format(
                        msg=msg,
                        failed_count=len(failed),
                        total_count=len(items),
                        failed=failed,
                    )
                )

    def not_contains_item(self, msg: str, collection: Iterable[object], item: object) -> None:
        """Проверяет отсутствие элемента в коллекции.

        Args:
            msg: Название шага проверки.
            collection: Проверяемая коллекция.
            item: Элемент, которого там быть не должно.
        """
        with self._runner.step(msg):
            if item in collection:
                self._runner.attach_actual(item)
                self._runner.fail(
                    CollectionFailureTemplate.NOT_CONTAINS_ITEM.format(
                        msg=msg,
                        item=item,
                    )
                )
