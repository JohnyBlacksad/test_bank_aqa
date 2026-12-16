"""Ошибки слоя инфраструктуры."""

from api.infrastructure.infrastructure_error.infra_error import InfrastructureError


class TransportConnectionError(InfrastructureError):
    """Не удалось достучаться до сервиса или получить ответ."""


class ResponseValidationError(InfrastructureError):
    """Ответ получен, но не подходит под схему DTO."""
