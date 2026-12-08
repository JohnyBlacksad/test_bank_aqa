from dishka import AsyncContainer, make_async_container

from api.platform.di import ApiProvider
from di_container.di import RootProvider


def build_container() -> AsyncContainer:
    return make_async_container(RootProvider(), ApiProvider())
