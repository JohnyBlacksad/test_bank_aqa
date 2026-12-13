from enum import StrEnum


class AdminErrors(StrEnum):
    USERNAME_BLANK = "Username cannot be blank"
    USERNAME_MIN_LENGTH = "Username must be at least 3 characters long"
    USERNAME_MAX_LENGTH = "Username cannot be longer than 15 characters"
    USERNAME_INVALID_CHARS = "Username can only contain Latin letters and numbers"
    PASSWORD_BLANK = "Password cannot be blank"
    PASSWORD_MIN_LENGTH = "Password must be at least 8 characters long"
    PASSWORD_INVALID_CHARS = "Password can only contain Latin letters, numbers and special characters"
    PASSWORD_UPPERCASE = "Password must contain at least one uppercase letter"
    PASSWORD_LOWERCASE = "Password must contain at least one lowercase letter"
    PASSWORD_DIGIT = "Password must contain at least one number"
    PASSWORD_SPECIAL = "Password must contain at least one special character"
