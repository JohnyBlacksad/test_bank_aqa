from enum import StrEnum


class ApiPrefix(StrEnum):
    '''Версии API'''

    V1 = '/api'

class Services(StrEnum):
    '''Категории ручек API'''

    AUTH = 'auth'
    ADMIN = 'admin'
    ACCOUNTS = 'account'
    CREDIT = 'credit'

class AuthEndpoint(StrEnum):
    '''Эндпойнты авторизации /auth/...'''

    LOGIN = 'token/login'

class AdminEndpoint(StrEnum):
    '''Ендпойнты администратора /admin/...'''

    CREATE = 'create'
    USERS = 'users'             # Получить список и удалить всех пользователей GET и DELETE методы
    USER_BY_ID = 'users/{id}'   # Удалить конкретного пользователя

class AccountEndpoint(StrEnum):
    '''Эндпойнты аккаунта /account/...'''
    
    CREATE = 'create'
    DEPOSIT = 'deposit'
    TRANSFER = 'transfer'
    TRANSACTIONS_BY_ID = 'transactions/{id}'

class CreditEndpoint(StrEnum):
    '''Эндпойнты кредитного аккаунта /credit/...'''

    REQUEST = 'request'
    REPAY = 'repay'
    HISTORY = 'history'

class UserRole(StrEnum):
    '''Роли аккаунтов'''
    
    USER = 'ROLE_USER'
    ADMIN = 'ROLE_ADMIN'
    CREDIT_ACCOUNT = 'ROLE_CREDIT_SECRET'