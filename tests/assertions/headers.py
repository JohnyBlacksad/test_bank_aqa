from typing import Self

import pytest
from pydantic import BaseModel

from api.domain.models.transport_meta import HeadersBag
from tests.assertions.base_assertions import BaseAssertions
from tests.config import VerificationSettings
from tests.registries.assertion_template import HeaderFailureTemplate


class HeadersAssertions(BaseAssertions):
    def __init__(
            self,
            subtests: pytest.Subtests,
            settings: VerificationSettings,
            headers: HeadersBag,
    ) -> None:
        super().__init__(subtests, settings)
        self._headers = headers

    def has_key(self, key: str) -> Self:
        normalized_key = key.lower()
        msg = f"Header {key!r} is present"

        with self.runner.step(msg):
            if normalized_key not in self._headers.items:
                self.runner.fail(
                    HeaderFailureTemplate.KEY_MISSING.format(
                        msg=msg,
                        key=key,
                        available_keys=sorted(self._headers.items.keys())
                    ))

        return self

    def not_has_key(self, key: str) -> Self:
        normalized_key = key.lower()
        msg = f"Header {key!r} is absent"

        with self.runner.step(msg):
            if normalized_key in self._headers.items:
                self.runner.fail(HeaderFailureTemplate.KEY_PRESENT.format(
                    msg=msg,
                    key=key,
                    actual=self._headers.items[normalized_key]
                ))

        return self

    def has_value(
            self,
            key: str,
            expected_value: str
    ) -> Self:
        normalized_key = key.lower()
        actual_value = self._headers.items.get(normalized_key)
        self.primitives.equals(
            msg=f"Header {key!r} == {expected_value}",
            actual=actual_value,
            expected=expected_value,
        )

        return self

    def contains_value(
            self,
            key: str,
            expected_substring: str,
    ) -> Self:
        normalized_key = key.lower()
        actual_value = self._headers.items.get(normalized_key)
        self.primitives.is_not_none(
            msg=f"Header {key!r} is present",
            actual=actual_value,
        )

        if actual_value is not None:
            self.primitives.contains_text(
                msg=f"Header {key!r} contains {expected_substring!r}",
                actual=actual_value,
                expected_substring=expected_substring,
            )

        return self

    def match_schema(
            self,
            expected: BaseModel,
            *,
            exclude: set[str] | None = None,
    ) -> Self:
        actual_model = type(expected).model_validate(self._headers.items)
        self.models.match(
            msg="Headers match expected schema",
            actual=actual_model,
            expected=expected,
            exclude=exclude,
        )

        return self
