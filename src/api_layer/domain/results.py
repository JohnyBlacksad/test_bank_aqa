from collections.abc import Mapping
from typing import Self

from pydantic import BaseModel, ConfigDict, Field

from api_layer.domain.exceptions import EmptyResultError, UnexpectedStatusCode


class ActionResult[T](BaseModel):
    '''Дженерик результата операции'''

    model_config = ConfigDict(frozen=True)

    code: int
    metadata: Mapping[str, str] = Field(default_factory=dict)
    raw_payload: str = ''
    data: T | None = None

    def expected_status(self, expected: int) -> Self:
        if self.code != expected:
            raise UnexpectedStatusCode(
                f"Expected status {expected}, got {self.code}.\nBody: {self.raw_payload}"
            )
        return self

    def unwrap(self) -> T:
        if self.data is None:
            raise EmptyResultError(
                f"Cannot unwrap empty data.\nStatus={self.code}\nBody={self.raw_payload})"
            )
        return self.data