"""Генераторы корректных и некорректных данных пользователя."""

import random
from typing import ClassVar

from faker import Faker

from api.domain.models.admin_schema import CreateUserRequestSchema
from api.registries.user_role_dto import UserRole


class UserGenerator:
    """Генерирует данные пользователя: корректные и нарушающие валидацию.

    Некорректные варианты строятся от корректных значений, поэтому нарушается
    ровно одно правило валидации за раз.
    """

    _RUSSIAN_ALPHA = "аАбБвВгГдДеЕёЁжЖзЗиИйЙкКлЛмМнНоОпПрРсСтТуУфФхХцЦчЧшШьЬщЩъЪэЭюЮяЯ"
    _faker: ClassVar[Faker] = Faker("en_US")

    @classmethod
    def generate_valid_username(cls, length: int = 10) -> str:
        """Корректное имя пользователя заданной длины.

        Состоит из латинских букв и цифр; при длине меньше 4 результат
        обрезается до запрошенной длины.

        Args:
            length: Желаемая длина имени.

        Returns:
            str: Имя пользователя длиной `length`.
        """
        raw = cls._faker.lexify(text="?" * max(2, length - 3)) + str(cls._faker.random_int(100, 9999))
        return raw[:length]

    @classmethod
    def generate_valid_password(cls, length: int = 12) -> str:
        """Корректный пароль: буквы обоих регистров, цифры и спецсимволы.

        Args:
            length: Длина пароля.

        Returns:
            str: Пароль, удовлетворяющий всем правилам валидации.
        """
        return cls._faker.password(length=length, special_chars=True, digits=True, upper_case=True, lower_case=True)

    @classmethod
    def generate_valid_user(
        cls,
        *,
        username: str | None = None,
        password: str | None = None,
        user_role: UserRole = UserRole.USER,
    ) -> CreateUserRequestSchema:
        """Корректный запрос на создание пользователя.

        Args:
            username: Имя пользователя; по умолчанию генерируется.
            password: Пароль; по умолчанию генерируется.
            user_role: Роль создаваемого пользователя.

        Returns:
            CreateUserRequestSchema: Запрос, проходящий валидацию.
        """
        return CreateUserRequestSchema(
            username=username if username is not None else cls.generate_valid_username(),
            password=password if password is not None else cls.generate_valid_password(),
            role=user_role,
        )

    @classmethod
    def generate_username_of_length(cls, length: int) -> str:
        """Имя пользователя заданной длины для проверки границ.

        Args:
            length: Длина имени.

        Returns:
            str: Имя пользователя длиной `length`.
        """
        return cls.generate_valid_username(length=length)

    @classmethod
    def generate_username_with_forbidden_char(cls) -> str:
        """Имя пользователя с недопустимым символом `_`."""
        return f"{cls.generate_valid_username(length=10)}_"

    @classmethod
    def generate_username_with_russian_chars(cls) -> str:
        """Имя пользователя с недопустимыми нелатинскими символами."""
        return f"{cls.generate_valid_username(length=10)}{''.join(random.choices(cls._RUSSIAN_ALPHA, k=2))}"

    @classmethod
    def generate_password_with_russian_chars(cls) -> str:
        """Пароль с недопустимыми нелатинскими символами."""
        return f"{cls._faker.password(length=9, special_chars=True, digits=True, upper_case=True, lower_case=True)}{
            ''.join(random.choices(cls._RUSSIAN_ALPHA, k=2))
        }"

    @classmethod
    def generate_blank_username(cls) -> str:
        """Пустое имя пользователя."""
        return ""

    @classmethod
    def generate_whitespace_username(cls) -> str:
        """Имя пользователя из пробелов допустимой длины."""
        return "   "

    @classmethod
    def generate_blank_password(cls) -> str:
        """Пустой пароль."""
        return ""

    @classmethod
    def generate_password_of_length(cls, length: int) -> str:
        """Пароль заданной длины для проверки границ.

        Args:
            length: Длина пароля.

        Returns:
            str: Пароль длиной `length`.
        """
        return cls._faker.password(length=length, special_chars=True, digits=True, upper_case=True, lower_case=True)

    @classmethod
    def generate_password_without_uppercase(cls) -> str:
        """Пароль без заглавных букв.

        Returns:
            str: Некорректный пароль из строчных букв, цифр и спецсимволов.
        """
        return cls._faker.password(length=12, special_chars=True, digits=True, upper_case=False, lower_case=True)

    @classmethod
    def generate_password_without_lowercase(cls) -> str:
        """Пароль без строчных букв.

        Returns:
            str: Некорректный пароль из заглавных букв, цифр и спецсимволов.
        """
        return cls._faker.password(length=12, special_chars=True, digits=True, upper_case=True, lower_case=False)

    @classmethod
    def generate_password_without_digits(cls) -> str:
        """Пароль без цифр.

        Returns:
            str: Некорректный пароль из букв и спецсимволов.
        """
        return cls._faker.password(length=12, special_chars=True, digits=False, upper_case=True, lower_case=True)

    @classmethod
    def generate_password_without_specials(cls) -> str:
        """Пароль без спецсимволов.

        Returns:
            str: Некорректный пароль только из букв и цифр.
        """
        return cls._faker.password(length=12, special_chars=False, digits=True, upper_case=True, lower_case=True)

    @classmethod
    def generate_invalid_user(
        cls,
        *,
        username: str | None = None,
        password: str | None = None,
        user_role: UserRole = UserRole.USER,
    ) -> CreateUserRequestSchema:
        """Запрос на создание пользователя, не проходящий валидацию.

        Модель строится через `model_construct`, поэтому pydantic не проверяет
        значения и запрос можно отправить с заведомо некорректными данными.

        Args:
            username: Имя пользователя; по умолчанию генерируется корректное.
            password: Пароль; по умолчанию генерируется корректный.
            user_role: Роль пользователя в запросе.

        Returns:
            CreateUserRequestSchema: Запрос без валидации.
        """
        return CreateUserRequestSchema.model_construct(
            username=username if username is not None else cls.generate_valid_username(),
            password=password if password is not None else cls.generate_valid_password(),
            role=user_role,
        )
