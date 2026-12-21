"""Вложение данных проверки в отчёт Allure."""

import json
from collections.abc import Iterable, Mapping
from typing import Any, TypedDict

import allure
from pydantic import BaseModel

from tests.registries.assertion_template import AllureAttachmentName, DiffMarker


class FieldDiff(TypedDict):
    """Ожидаемое и фактическое значение одного расходящегося поля."""

    expected: object
    actual: object


def _to_jsonable(value: object) -> Any:
    """Готовит значение проверки к сериализации в JSON.

    Модели Pydantic раскрываются в словарь, остальные значения отдаются как есть.

    Args:
        value: Значение из данных проверки.

    Returns:
        Значение, пригодное для передачи в `json.dumps`.
    """
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    return value


def dumps(value: object) -> str:
    """Сериализует данные проверки в отформатированный JSON.

    Args:
        value: Сериализуемые данные.

    Returns:
        JSON-строка с отступом 2 и неэкранированным юникодом; несериализуемые
        значения приводятся строкой.
    """
    return json.dumps(_to_jsonable(value), indent=2, ensure_ascii=False, default=str)


def attach_json(name: AllureAttachmentName, payload: object) -> None:
    """Прикладывает данные проверки к отчёту Allure в формате JSON.

    Args:
        name: Имя вложения отчёта.
        payload: Сериализуемые данные.
    """
    allure.attach(
        dumps(payload),
        name=name,
        attachment_type=allure.attachment_type.JSON,
    )


def build_diff(expected: object, actual: object) -> dict[str, FieldDiff]:
    """Строит дифф ожидаемых и фактических данных.

    Словари сравниваются по ключам, а значения, не являющиеся словарями, —
    как единое поле `DiffMarker.ROOT_VALUE`.

    Args:
        expected: Ожидаемые данные.
        actual: Фактические данные.

    Returns:
        Словарь расхождений; пустой, если данные совпадают.
    """
    if isinstance(expected, Mapping) and isinstance(actual, Mapping):
        diff: dict[str, FieldDiff] = {}
        for key in sorted(expected.keys() | actual.keys()):
            exp_val = expected.get(key, DiffMarker.MISSING_FIELD)
            act_val = actual.get(key, DiffMarker.MISSING_FIELD)
            if exp_val != act_val:
                diff[str(key)] = FieldDiff(expected=exp_val, actual=act_val)
        return diff

    if expected == actual:
        return {}

    return {DiffMarker.ROOT_VALUE: FieldDiff(expected=expected, actual=actual)}


def build_missing_diff(missing: Iterable[object]) -> dict[str, FieldDiff]:
    """Строит дифф элементов, отсутствующих в фактических данных.

    Используется для проверки подмножества: каждый недостающий элемент
    отмечается как отсутствующий в фактических данных.

    Args:
        missing: Элементы, которые не нашлись в фактических данных.

    Returns:
        Дифф вида «элемент — `[НЕТ ПОЛЯ]`», отсортированный по строковому виду.
    """
    return {str(item): FieldDiff(expected=item, actual=DiffMarker.MISSING_FIELD) for item in sorted(missing, key=str)}


def attach_comparison(
    expected: object,
    actual: object,
    *,
    diff: Mapping[str, FieldDiff] | None = None,
) -> None:
    """Прикладывает ожидаемые и фактические данные и их дифф к отчёту Allure.

    Дифф прикладывается только когда данные действительно расходятся.

    Args:
        expected: Ожидаемые данные.
        actual: Фактические данные.
        diff: Готовый дифф; по умолчанию строится из `expected` и `actual`.
    """
    attach_json(AllureAttachmentName.EXPECTED_JSON, expected)
    attach_json(AllureAttachmentName.ACTUAL_JSON, actual)

    resolved_diff = build_diff(expected, actual) if diff is None else diff
    if resolved_diff:
        attach_json(AllureAttachmentName.DIFF_JSON, resolved_diff)


def attach_actual(actual: object) -> None:
    """Прикладывает фактические данные проверки к отчёту Allure.

    Используется для проверок без ожидаемого значения — границ диапазона,
    условия и наборов отклонённых элементов.

    Args:
        actual: Фактические данные.
    """
    attach_json(AllureAttachmentName.ACTUAL_JSON, actual)
