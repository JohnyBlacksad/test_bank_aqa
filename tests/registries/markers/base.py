from enum import StrEnum


class BaseMarkerEnum(StrEnum):
    description: str

    def __new__(cls, value: str, description: str) -> "BaseMarkerEnum":
        obj = super().__new__(cls, value)
        obj._value_ = value
        obj.description = description
        return obj
