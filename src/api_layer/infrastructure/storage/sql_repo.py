from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

from api_layer.domain.entities import (
    Account,
    Credit,
    User,
)
from api_layer.domain.exceptions import FrameworkError

# TODO Вынести иссключения в отдельный файл

class StorageError(FrameworkError):
    '''Ошибки при взаимодействии с БД'''


class SqlBankRepository:
    '''Реализация порта `IBankRepository`'''

    def __init__(self, db_url: str) -> None:
        self._engine: Engine = create_engine(db_url, pool_pre_ping=True)


    def close(self) -> None:
        '''Закрывает пул подключений к БД'''
        self._engine.dispose()


    def get_user_by_id(self, user_id: int) -> User | None:
        '''Проверка User по ID в БД'''
        query = text('SELECT id, username, role FROM users WHERE id = :id')
        try:
            with self._engine.connect() as conn:
                row = conn.execute(query, {'id': user_id}).mappings().first()
                if row is None:
                    return None
                return User.model_validate(dict(row))
        except SQLAlchemyError as exc:
            raise StorageError(
                f"Failed to query user id={user_id}",                           # TODO хардкод в message иссключения. Вынести в другой файл
                cause=exc,
            ) from exc

    def get_account_by_id(self, account_id: int) -> Account | None:
        '''Проверка Account по ID в БД'''
        query = text('SELECT id, number, balance FROM accounts WHERE id = :id')
        try:
            with self._engine.connect() as conn:
                row = conn.execute(query, {'id': account_id}).mappings().first()
                if row is None:
                    return None
                return Account.model_validate(dict(row))
        except SQLAlchemyError as exc:
            raise StorageError(
                f"Failed to query account id={account_id}",                     # TODO хардкод в message иссключения. Вынести в другой файл
                cause=exc,
            ) from exc

    def get_credit_by_id(self, credit_id: int) -> Credit | None:
        '''Проверка Credit по ID в БД'''
        query = text(
            '''
            SELECT id, account_id, amount, term_months, balance, created_at 
            FROM credits WHERE id = :id
            '''
        )
        try:
            with self._engine.connect() as conn:
                row = conn.execute(query, {'id': credit_id}).mappings().first()
                if row is None:
                    return None
                return Credit.model_validate(dict(row))
        except SQLAlchemyError as exc:
            raise StorageError(
                f'Failed to query credit id={credit_id}',                        # TODO хардкод в message иссключения. Вынести в другой файл
                cause=exc,
            ) from exc