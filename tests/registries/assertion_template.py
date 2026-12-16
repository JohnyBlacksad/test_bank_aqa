"""Шаблоны сообщений о неудаче проверок."""

from enum import StrEnum


class PrimitiveFailureTemplate(StrEnum):
    """Шаблоны сообщений для примитивных проверок.

    Attributes:
        NOT_EQUAL: Значения не равны.
        NOT_GREATER_THAN: Значение не больше заданного.
        NOT_GREATER_OR_EQUAL: Значение не больше или равно заданному.
        NOT_LESS_OR_EQUAL: Значение не меньше или равно заданному.
        NOT_IN_RANGE: Значение вне диапазона.
        EXPECTED_VALUE_GOT_NONE: Ожидалось значение, получено `None`.
        EXPECTED_NONE_GOT_VALUE: Ожидалось `None`, получено значение.
        WRONG_TYPE: Неверный тип значения.
        SUBSTRING_NOT_FOUND: Подстрока не найдена в строке.
    """

    NOT_EQUAL = "{msg}\nExpected: {expected!r}\nActual: {actual!r}"
    NOT_GREATER_THAN = "{msg}\nExpected > {min_value!r}, actual: {actual!r}"
    NOT_GREATER_OR_EQUAL = "{msg}\nExpected >= {min_value!r}, actual: {actual!r}"
    NOT_LESS_OR_EQUAL = "{msg}\nExpected <= {max_value!r}, actual: {actual!r}"
    NOT_IN_RANGE = "{msg}\nExpected value in [{min_value!r}, {max_value!r}], actual: {actual!r}"
    EXPECTED_VALUE_GOT_NONE = "{msg}\nExpected value, got None"
    EXPECTED_NONE_GOT_VALUE = "{msg}\nExpected None, got {actual!r}"
    WRONG_TYPE = "{msg}\nExpected type {expected_type}, got {actual_type}"
    SUBSTRING_NOT_FOUND = "{msg}\nSubstring {substring!r} not found in {actual!r}"


class CollectionFailureTemplate(StrEnum):
    """Шаблоны сообщений для проверок коллекций.

    Attributes:
        SUBSET_MISSING: В коллекции отсутствуют ожидаемые элементы.
        WRONG_LENGTH: Длина коллекции не совпадает с ожидаемой.
        PREDICATE_FAILED: Предикат не выполнился для части элементов.
        NOT_CONTAINS_ITEM: Неожиданный элемент присутствует в коллекции.
    """

    SUBSET_MISSING = "{msg}\nElements not found: {diff!r}"
    WRONG_LENGTH = "{msg}\nExpected length: {expected_len}, actual: {actual_len}"
    PREDICATE_FAILED = "{msg}\nFailed for {failed_count} of {total_count} elements: {failed!r}"
    NOT_CONTAINS_ITEM = "{msg}\nЭлемент {item!r} присутствует в коллекции"


class ModelFailureTemplate(StrEnum):
    """Шаблон сообщения о расхождении полей моделей."""

    FIELDS_MISMATCH = "{msg}\nFields error: {fields}"


class DiffMarker(StrEnum):
    """Маркер отсутствующего поля в диффе моделей.

    Attributes:
        MISSING_FIELD: Поле есть только в одной из моделей.
    """

    MISSING_FIELD = "[MISSING]"


class AllureAttachmentName(StrEnum):
    """Имена вложений Allure для данных проверки.

    Attributes:
        EXPECTED_JSON: Ожидаемые данные в JSON.
        ACTUAL_JSON: Фактические данные в JSON.
        DIFF_JSON: Дифф ожидаемых и фактических данных.
    """

    EXPECTED_JSON = "Expected JSON"
    ACTUAL_JSON = "Actual JSON"
    DIFF_JSON = "Diff (expected vs actual)"


class HeaderFailureTemplate(StrEnum):
    """Шаблоны сообщений для проверок заголовков.

    Attributes:
        KEY_MISSING: Ожидаемый заголовок отсутствует.
        KEY_PRESENT: Заголовок присутствует, хотя не должен.
    """

    KEY_MISSING = "{msg}\nHeader {key!r} not found. Available headers:\n{available_keys}"
    KEY_PRESENT = "{msg}\nHeader {key!r} should not be present, got:\n{actual!r}"
