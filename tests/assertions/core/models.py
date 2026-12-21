"""Проверки моделей Pydantic с диффом полей."""

from pydantic import (
    BaseModel,
    JsonValue,
)

from tests.assertions.core.attachments import build_diff
from tests.assertions.core.runner import StepRunner
from tests.registries.assertion_template import ModelFailureTemplate


class ModelAssertions:
    """Сравнение моделей Pydantic по полям.

    При расхождении прикладывает фактический JSON, ожидаемый JSON и дифф
    отчёта Allure, а затем падает со списком расходящихся полей.
    """

    def __init__(self, runner: StepRunner) -> None:
        """Сохраняет раннер шагов.

        Args:
            runner: Раннер шагов проверок.
        """
        self._runner = runner

    def match(
        self,
        msg: str,
        actual: BaseModel,
        expected: BaseModel,
        *,
        exclude: set[str] | None = None,
        only_common_fields: bool = True,
    ) -> None:
        """Сравнивает две модели по полям.

        Args:
            msg: Название шага проверки.
            actual: Фактическая модель.
            expected: Эталонная модель.
            exclude: Поля, исключаемые из сравнения.
            only_common_fields: Если `True`, сравнивать только поля, присутствующие
                в обеих моделях.
        """
        with self._runner.step(msg):
            exclude = exclude or set()
            actual_dict: dict[str, JsonValue] = actual.model_dump(mode="json", exclude=exclude)
            expected_dict: dict[str, JsonValue] = expected.model_dump(mode="json", exclude=exclude)

            if only_common_fields:
                actual_dict = {k: v for k, v in actual_dict.items() if k in expected_dict}

            if actual_dict != expected_dict:
                diff = build_diff(expected_dict, actual_dict)
                self._runner.attach_comparison(expected_dict, actual_dict, diff=diff)
                self._runner.fail(
                    ModelFailureTemplate.FIELDS_MISMATCH.format(
                        msg=msg,
                        fields=list(diff.keys()),
                    )
                )
