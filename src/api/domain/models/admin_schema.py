from api.domain.models.auth_schema import UserBaseSchema
from api.domain.models.base_schema import BaseSchema
from api.registries.user_role_dto import UserRole


class CreateUserRequestSchema(BaseSchema):
    username: str
    password: str
    role: UserRole


class CreateUserResponseSchema(UserBaseSchema):
    id: int
    password: str


class GetUsersResponseSchema(UserBaseSchema):
    id: int


class DeleteAllUserResponseSchema(BaseSchema):
    message: str
    deleted_count: int


class DeleteUserByIdResponseSchema(BaseSchema):
    message: str
