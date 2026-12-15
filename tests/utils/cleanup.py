from http import HTTPStatus

from api.application.admin_facade import AdminFacade
from api.domain.framework_error.error import DomainError
from api.domain.models.transport_meta import HttpMetadata


async def cleanup_user(admin_facade: AdminFacade, user_id: int) -> None:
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
