from api.domain.enums.user_role import UserRole
from api.domain.models.base_schema import BaseSchema


class UserSchema(BaseSchema):
    username: str
    password: str
    role: UserRole


class AuthUserRequestSchema(BaseSchema):
    username: str
    password: str


class AuthUserResponseSchema(BaseSchema):
    token: str
    user: UserSchema
