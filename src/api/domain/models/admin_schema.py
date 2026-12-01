from base_schema import BaseSchema
from enums.user_role import UserRole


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