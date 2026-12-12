from typing import ClassVar

from faker import Faker

from api.domain.models.admin_schema import CreateUserRequestSchema
from api.registries.user_role_dto import UserRole


class UserGenerator:
    _faker: ClassVar[Faker] = Faker("en_US")

    @classmethod
    def generate_valid_username(cls, length: int = 10) -> str:
        raw = cls._faker.lexify(text="?" * max(2, length - 3)) + str(cls._faker.random_int(100, 9999))
        return raw[:length]

    @classmethod
    def generate_valid_password(cls, length: int = 12) -> str:
        return cls._faker.password(length=length, special_chars=True, digits=True, upper_case=True, lower_case=True)

    @classmethod
    def generate_valid_user(
        cls,
        *,
        username: str | None = None,
        password: str | None = None,
        user_role: UserRole = UserRole.USER,
    ) -> CreateUserRequestSchema:

        return CreateUserRequestSchema(
            username=username if username is not None else cls.generate_valid_username(),
            password=password if password is not None else cls.generate_valid_password(),
            role=user_role,
        )

    @classmethod
    def generate_invalid_user(
        cls,
        *,
        username: str | None = None,
        password: str | None = None,
        user_role: UserRole = UserRole.USER,
    ) -> CreateUserRequestSchema:
        return CreateUserRequestSchema.model_construct(
            username=username if username is not None else cls.generate_valid_username(),
            password=password if password is not None else cls.generate_valid_password(),
            role=user_role,
        )
