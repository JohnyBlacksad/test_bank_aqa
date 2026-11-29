from collections.abc import Mapping
from typing import Self

from pydantic import BaseModel, ConfigDict

from api_layer.domain.exceptions import EmptyResultError, UnexpectedStatusCode


class ActionResult[T](BaseModel):
    '''Дженерик результата операции'''

    model_config = ConfigDict(frozen=True)

    status_code: int
    headers: Mapping[str, str]
    raw_body: str
    data: T | None = None

    def expected_status(self, expected: int) -> Self:
        if self.status_code != expected:
            raise UnexpectedStatusCode(
                f"Expected status {expected}, got {self.status_code}.\nBody: {self.raw_body}"
            )
        return self

    def unwrap(self) -> T:
        if self.data is None:
            raise EmptyResultError(
                f"Cannot unwrap empty data.\nStatus={self.status_code}\nBody={self.raw_body})"
            )
        return self.data