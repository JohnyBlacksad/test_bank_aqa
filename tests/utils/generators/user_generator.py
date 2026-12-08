from typing import ClassVar

from faker import Faker

from api.domain.models.admin_schema import CreateUserRequestSchema
from api.registries.user_role_dto import UserRole


class UserGenerator:
    _faker: ClassVar[Faker] = Faker("en_US")

    @staticmethod
    def generate_valid_user(
        *,
        username: str | None = None,
        password: str | None = None,
        user_role: UserRole = UserRole.USER,
        ) -> CreateUserRequestSchema:

        return CreateUserRequestSchema(
            username=username or \
                f"{UserGenerator._faker.user_name()}{UserGenerator._faker.random_int(10, 9999)}"[:15],
            password=password or UserGenerator._faker.password(length=12),
            role=user_role,
        )

    @staticmethod
    def generate_invalid_user(
        *,
        username: str = "",
        password: str = "123",
        user_role: UserRole = UserRole.USER,
    ) -> CreateUserRequestSchema:
        return CreateUserRequestSchema.model_construct(
            username=username,
            password=password,
            role=user_role,
        )
