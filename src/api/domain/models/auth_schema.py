from api.registries.user_role_dto import UserRole
from api.domain.models.base_schema import BaseSchema


class UserBaseSchema(BaseSchema):
    username: str
    role: UserRole


class AuthUserRequestSchema(BaseSchema):
    username: str
    password: str


class AuthUserResponseSchema(BaseSchema):
    token: str
    user: UserBaseSchema
