from api.domain.enums.user_role import UserRole
from api.domain.models.base_schema import BaseSchema


class CreateUserRequestSchema(BaseSchema):
    username: str
    password: str
    role: UserRole


class CreateUserResponseSchema(BaseSchema):
    id: int
    username: str
    password: str
    role: UserRole


class DeleteAllUserResponseSchema(BaseSchema):
    message: str
    deleted_count: int


class DeleteUserByIdResponseSchema(BaseSchema):
    message: str
