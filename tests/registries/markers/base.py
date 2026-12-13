from enum import StrEnum


class BaseMarkerEnum(StrEnum):
    __test__ = False

    description: str

    def __new__(cls, value: str, description: str) -> "BaseMarkerEnum":
        obj = str.__new__(cls, value)
        obj._value_ = value
        obj.description = description
        return obj
