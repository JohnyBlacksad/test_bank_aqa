"""Очистка данных после тестов."""

from http import HTTPStatus

from api.application.admin_facade import AdminFacade
from api.domain.framework_error.error import DomainError
from api.domain.models.transport_meta import HttpMetadata


async def cleanup_user(admin_facade: AdminFacade, user_id: int) -> None:
    """Удаляет пользователя через админ-фасад.

    Отсутствие пользователя не считается ошибкой: `404` игнорируется, чтобы
    очистку можно было повторять. Любая другая неудача превращается в `DomainError`.

    Args:
        admin_facade: Админ-фасад с активным HTTP-клиентом.
        user_id: Идентификатор удаляемого пользователя.

    Raises:
        DomainError: Если удаление не удалось по причине, отличной от `404`.
    """
    wrapper = await admin_facade.delete_user_by_id(user_id=user_id, strict=False)

    if wrapper.is_success:
        return

    metadata = wrapper.metadata
    if isinstance(metadata, HttpMetadata) and metadata.status_code == HTTPStatus.NOT_FOUND:
        return

    raise DomainError(
        f"Cleanup failed to delete user id={user_id}",
        operation="cleanup_user",
        details={
            "user_id": user_id,
            "error_message": wrapper.error_message,
            "metadata": metadata.model_dump(mode="json"),
        },
    )
