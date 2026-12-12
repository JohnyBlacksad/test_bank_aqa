from enum import StrEnum


class PrimitiveFailureTemplate(StrEnum):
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
    SUBSET_MISSING = "{msg}\nElements not found: {diff!r}"
    WRONG_LENGTH = "{msg}\nExpected length: {expected_len}, actual: {actual_len}"
    PREDICATE_FAILED = "{msg}\nFailed for {failed_count} of {total_count} elements: {failed!r}"
    NOT_CONTAINS_ITEM = "{msg}\nЭлемент {item!r} присутствует в коллекции"


class ModelFailureTemplate(StrEnum):
    FIELDS_MISMATCH = "{msg}\nFields error: {fields}"


class PollingFailureTemplate(StrEnum):
    TIMEOUT_EXCEEDED = "{msg}: not completed within {timeout}s.\n{details}"
    LAST_RESULT_DETAIL = "Last result: {result!r}"
    LAST_EXCEPTION_DETAIL = "Last exception: {exc!r}"


class DiffMarker(StrEnum):
    MISSING_FIELD = "[MISSING]"


class AllureAttachmentName(StrEnum):
    EXPECTED_JSON = "Expected JSON"
    ACTUAL_JSON = "Actual JSON"
    DIFF_JSON = "Diff (expected vs actual)"


class HeaderFailureTemplate(StrEnum):
    KEY_MISSING = "{msg}\nHeader {key!r} not found. Available headers:\n{available_keys}"
    KEY_PRESENT = "{msg}\nHeader {key!r} should not be present, got:\n{actual!r}"
