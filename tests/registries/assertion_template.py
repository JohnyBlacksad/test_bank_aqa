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

    NOT_EQUAL = "{msg}\nОжидалось: {expected!r}\nФактически: {actual!r}"
    NOT_GREATER_THAN = "{msg}\nОжидалось > {min_value!r}, фактически: {actual!r}"
    NOT_GREATER_OR_EQUAL = "{msg}\nОжидалось >= {min_value!r}, фактически: {actual!r}"
    NOT_LESS_OR_EQUAL = "{msg}\nОжидалось <= {max_value!r}, фактически: {actual!r}"
    NOT_IN_RANGE = "{msg}\nОжидалось значение в [{min_value!r}, {max_value!r}], фактически: {actual!r}"
    EXPECTED_VALUE_GOT_NONE = "{msg}\nОжидалось значение, получено `None`"
    EXPECTED_NONE_GOT_VALUE = "{msg}\nОжидалось `None`, получено {actual!r}"
    WRONG_TYPE = "{msg}\nОжидался тип {expected_type}, получен {actual_type}"
    SUBSTRING_NOT_FOUND = "{msg}\nПодстрока {substring!r} не найдена в {actual!r}"


class CollectionFailureTemplate(StrEnum):
    """Шаблоны сообщений для проверок коллекций.

    Attributes:
        SUBSET_MISSING: В коллекции отсутствуют ожидаемые элементы.
        WRONG_LENGTH: Длина коллекции не совпадает с ожидаемой.
        PREDICATE_FAILED: Предикат не выполнился для части элементов.
        NOT_CONTAINS_ITEM: Неожиданный элемент присутствует в коллекции.
    """

    SUBSET_MISSING = "{msg}\nНе найдены элементы: {diff!r}"
    WRONG_LENGTH = "{msg}\nОжидалась длина: {expected_len}, фактически: {actual_len}"
    PREDICATE_FAILED = "{msg}\nПровалилось {failed_count} из {total_count} элементов: {failed!r}"
    NOT_CONTAINS_ITEM = "{msg}\nЭлемент {item!r} присутствует в коллекции"


class ModelFailureTemplate(StrEnum):
    """Шаблон сообщения о расхождении полей моделей."""

    FIELDS_MISMATCH = "{msg}\nПоля с расхождением: {fields}"


class DiffMarker(StrEnum):
    """Маркеры расхождения в диффе данных проверки.

    Attributes:
        MISSING_FIELD: Поле есть только в одной из сторон сравнения.
        ROOT_VALUE: Корневой ключ диффа для значений не-словарного типа.
    """

    MISSING_FIELD = "[НЕТ ПОЛЯ]"
    ROOT_VALUE = "[ЗНАЧЕНИЕ]"


class AllureAttachmentName(StrEnum):
    """Имена вложений Allure для данных проверки.

    Attributes:
        EXPECTED_JSON: Ожидаемые данные в JSON.
        ACTUAL_JSON: Фактические данные в JSON.
        DIFF_JSON: Дифф ожидаемых и фактических данных.
    """

    EXPECTED_JSON = "Ожидаемый JSON"
    ACTUAL_JSON = "Фактический JSON"
    DIFF_JSON = "Дифф (ожидаемое против фактического)"


class HeaderFailureTemplate(StrEnum):
    """Шаблоны сообщений для проверок заголовков.

    Attributes:
        KEY_MISSING: Ожидаемый заголовок отсутствует.
        KEY_PRESENT: Заголовок присутствует, хотя не должен.
    """

    KEY_MISSING = "{msg}\nЗаголовок {key!r} не найден. Доступные заголовки:\n{available_keys}"
    KEY_PRESENT = "{msg}\nЗаголовок {key!r} не должен присутствовать, получен:\n{actual!r}"
