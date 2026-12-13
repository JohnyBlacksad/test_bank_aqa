from collections.abc import Callable
from http import HTTPStatus

import allure
import pytest

from api.application.user_facade import UserFacade
from api.domain.models.admin_schema import CreateUserResponseSchema
from api.domain.models.auth_schema import (
    AuthUserRequestSchema,
    AuthUserResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from tests.assertions.transport.response import ResponseAssertions
from tests.registries.allure_registries.allure_feature_labels import AllureFeature
from tests.registries.allure_registries.allure_story_labels import AllureStory
from tests.registries.allure_registries.allure_suite_labels import AllureSuite
from tests.registries.business_rules import BackendErrorTemplate

AuthAssertions = Callable[[ResponseWrapper[AuthUserResponseSchema]], ResponseAssertions[AuthUserResponseSchema]]


@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.AUTH)
@pytest.mark.regress
@pytest.mark.fast
@pytest.mark.auth
class TestNegativeAuth:
    @allure.story(AllureStory.LOGIN)
    @pytest.mark.asyncio
    async def test_login_with_invalid_password_reject(
        self,
        registered_user: CreateUserResponseSchema,
        user_facade: UserFacade,
        invalid_password: str,
        response_assertions: AuthAssertions,
    ) -> None:
        wrapper = await user_facade.authorization(
            AuthUserRequestSchema(
                username=registered_user.username,
                password=invalid_password,
            ),
            strict=False,
        )

        assertions = response_assertions(wrapper)
        assertions.is_failed()
        assertions.has_error_message(BackendErrorTemplate.INVALID_CREDENTIALS)
        assertions.as_http().has_status_code(HTTPStatus.UNAUTHORIZED)
