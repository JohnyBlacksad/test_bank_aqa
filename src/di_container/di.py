from dishka import Provider, Scope, provide

from api.platform.config import ApiSettings
from settings import Settings


class RootProvider(Provider):
    @provide(scope=Scope.APP)
    def get_settings(self) -> Settings:
        return Settings()


    @provide(scope=Scope.APP)
    def get_api_settings(self, settings: Settings) -> ApiSettings:
        return settings.api
