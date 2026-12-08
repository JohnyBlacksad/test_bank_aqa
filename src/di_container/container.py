from dishka import AsyncContainer, make_async_container

from di_container.api_provider import ApiProvider


def build_container() -> AsyncContainer:
    return make_async_container(ApiProvider())
