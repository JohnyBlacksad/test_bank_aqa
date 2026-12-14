import json
from collections.abc import Mapping
from typing import ClassVar

type ScalarValue = str | int | float | bool | None
type PayloadValue = ScalarValue | list[PayloadValue] | Mapping[str, PayloadValue]
type QueryParams = Mapping[str, str | int | float | bool]


class PayloadFormatter:
    SENSITIVE_KEYS: ClassVar[frozenset[str]] = frozenset({"password", "token", "authorization", "secret"})

    def __init__(self, body_limit: int = 10000) -> None:
        self._body_limit = body_limit

    def mask(self, value: PayloadValue) -> PayloadValue:
        if isinstance(value, Mapping):
            return {
                key: ("***" if key.lower() in self.SENSITIVE_KEYS else self.mask(item)) for key, item in value.items()
            }
        if isinstance(value, list):
            return [self.mask(item) for item in value]
        return value

    def dump(self, value: PayloadValue) -> str:
        if value is None:
            return "-"
        return json.dumps(self.mask(value), ensure_ascii=False)

    def truncate(self, text: str) -> str:
        if len(text) <= self._body_limit:
            return text
        return f"{text[: self._body_limit]}... (truncated, {len(text)} chars)"

    def format_body(self, text: str) -> str:
        if not text.strip():
            return "-"
        try:
            parsed: PayloadValue = json.loads(text)
        except json.JSONDecodeError:
            return self.truncate(text)
        return self.truncate(self.dump(parsed))
