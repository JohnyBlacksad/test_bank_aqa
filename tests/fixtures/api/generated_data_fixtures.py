import pytest

from api.domain.models.admin_schema import CreateUserRequestSchema
from tests.utils.generators.user_generator import UserGenerator


@pytest.fixture
def user_payload() -> CreateUserRequestSchema:
    return UserGenerator.generate_valid_user()
