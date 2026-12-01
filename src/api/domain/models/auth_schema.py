from base_schema import BaseSchema
from enums.user_role import UserRole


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