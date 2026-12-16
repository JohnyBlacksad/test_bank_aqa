"""Проверки моделей Pydantic с диффом полей."""

import json
from typing import TypedDict

import allure
from pydantic import (
    BaseModel,
    JsonValue,
)

from tests.assertions.core.runner import StepRunner
from tests.registries.assertion_template import (
    AllureAttachmentName,
    DiffMarker,
    ModelFailureTemplate,
)


class FieldDiff(TypedDict):
    """Ожидаемое и фактическое значение одного расходящегося поля."""

    expected: JsonValue
    actual: JsonValue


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
                diff = self._build_dict_diff(actual_dict, expected_dict)
                self._attach_diff(actual_dict, expected_dict, diff)
                self._runner.fail(
                    ModelFailureTemplate.FIELDS_MISMATCH.format(
                        msg=msg,
                        fields=list(diff.keys()),
                    )
                )

    @staticmethod
    def _build_dict_diff(
        actual_dict: dict[str, JsonValue],
        expected_dict: dict[str, JsonValue],
    ) -> dict[str, FieldDiff]:
        all_keys = actual_dict.keys() | expected_dict.keys()
        diff: dict[str, FieldDiff] = {}

        for key in sorted(all_keys):
            act_val = actual_dict.get(key, DiffMarker.MISSING_FIELD)
            exp_val = expected_dict.get(key, DiffMarker.MISSING_FIELD)

            if act_val != exp_val:
                diff[key] = FieldDiff(expected=exp_val, actual=act_val)

        return diff

    @staticmethod
    def _attach_diff(
        actual_dict: dict[str, JsonValue],
        expected_dict: dict[str, JsonValue],
        diff: dict[str, FieldDiff],
    ) -> None:
        allure.attach(
            json.dumps(actual_dict, indent=2, ensure_ascii=False),
            name=AllureAttachmentName.ACTUAL_JSON,
            attachment_type=allure.attachment_type.JSON,
        )
        allure.attach(
            json.dumps(expected_dict, indent=2, ensure_ascii=False),
            name=AllureAttachmentName.EXPECTED_JSON,
            attachment_type=allure.attachment_type.JSON,
        )
        allure.attach(
            json.dumps(diff, indent=2, ensure_ascii=False),
            name=AllureAttachmentName.DIFF_JSON,
            attachment_type=allure.attachment_type.JSON,
        )
