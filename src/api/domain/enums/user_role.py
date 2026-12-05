from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "ROLE_ADMIN"
    USER = "ROLE_USER"
    CREDIT_USER = "ROLE_CREDIT_SECRET"
