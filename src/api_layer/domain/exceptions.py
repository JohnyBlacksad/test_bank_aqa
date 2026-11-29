


class FrameworkError(Exception):
    '''Корневое иссклюение всей платформы'''

    def __init__(
            self, 
            message: str, 
            *, 
            cause: BaseException | None = None
        ) -> None:
        
        super().__init__(message)
        if cause is not None:
            self.__cause__ = cause


class DomainError(FrameworkError):
    '''Ошибки бизнес-контрактов и инвариантов ядра'''

class UnexpectedStatusCode(DomainError):
    '''Фактический статус-код ответа не совпадает с ожидаемым'''

class EmptyResultError(DomainError):
    '''Попытка извлечь сущность из ответа с пустым телом (data is None)'''

class CleanupVerificationError(DomainError):
    '''Сущность осталась в хранилище после выполнения очистки'''
