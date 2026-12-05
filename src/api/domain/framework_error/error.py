from api.domain.framework_error.base_error import FrameworkError


class DomainError(FrameworkError):

    def __init__(
            self,
            message: str,
            *,
            operation: str | None = None,
            details: dict[str, object] | None = None,
            stack_depth: int = 1
        ) -> None:
        super().__init__(
            message,
            layer="DOMAIN",
            operation=operation,
            details=details,
            stack_depth=stack_depth + 1
        )


class EntityValidateError(DomainError):
    '''Ошибка валидации входных данных'''


class UnauthorizedDomainError(DomainError):
    '''Пользователь не аутентифицрован'''


class ForbiddenDomainError(DomainError):
    '''Недостаточно прав для выполнения операции'''


class EntityNotFoundError(DomainError):
    '''Запрашиваемый объект не найден'''
