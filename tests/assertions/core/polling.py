import asyncio
import time
from collections.abc import (
    Awaitable, 
    Callable
)

from api.platform.config import VerificationSettings
from tests.assertions.core.runner import StepRunner
from tests.enums.assertion_template import PollingFailureTemplate


class PollingAssertions:
    def __init__(
            self, 
            runner: StepRunner, 
            settings: VerificationSettings
        ) -> None:
        self._runner = runner
        self._settings = settings

    async def eventually[PolledT](
            self,
            msg: str,
            fetcher: Callable[[], Awaitable[PolledT]],
            predicate: Callable[[PolledT], bool],
            *,
            timeout: float | None = None,
            interval: float | None = None,
    ) -> PolledT:
        effective_timeout = timeout if timeout else self._settings.poll_timeout_sec
        effective_interval = interval if interval else self._settings.poll_interval_sec

        with self._runner.step(f"{msg} (timeout={effective_timeout})"):
            deadline = time.monotonic() + effective_timeout
            last_result: PolledT | None = None
            last_exc: Exception | None = None

            while time.monotonic() < deadline:
                try:
                    last_result = await fetcher()
                    if predicate(last_result):
                        return last_result
                except Exception as exc:
                    last_exc = exc

                await asyncio.sleep(effective_interval)

            details = (
                PollingFailureTemplate.LAST_RESULT_DETAIL.format(result=last_result) 
                if last_result else 
                PollingFailureTemplate.LAST_EXCEPTION_DETAIL.format(exc=last_exc)
            )

            self._runner.fail(
                PollingFailureTemplate.TIMEOUT_EXCEEDED.format(
                    msg=msg,
                    timeout=effective_timeout,
                    details=details,
                )
            )