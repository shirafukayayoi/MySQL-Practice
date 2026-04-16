from __future__ import annotations

from typing import Any

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
except Exception:  # pragma: no cover - optional dependency
    mysql = None

    class MySQLError(Exception):
        pass


from .bootstrap import build_schema_sql, build_seed_sql
from .config import ConnectionConfig


class DependencyMissingError(RuntimeError):
    """Raised when mysql-connector-python is unavailable."""


class DatabaseConnectionError(RuntimeError):
    """Raised when MySQL cannot be reached or configured."""


class DatabaseManager:
    def __init__(self, config: ConnectionConfig) -> None:
        self.config = config
        if "mysql" not in globals() or mysql is None:
            raise DependencyMissingError(
                "mysql-connector-python が見つかりません。`python -m pip install -r requirements.txt` を実行してください。"
            )

    def _connect(self, include_database: bool = True):
        kwargs = {
            "host": self.config.host,
            "port": self.config.port,
            "user": self.config.user,
            "password": self.config.password,
            "autocommit": True,
        }
        if include_database:
            kwargs["database"] = self.config.database
        try:
            return mysql.connector.connect(**kwargs)
        except MySQLError as exc:  # pragma: no cover - requires MySQL server
            raise DatabaseConnectionError(f"MySQLに接続できませんでした: {exc}") from exc

    def test_connection(self) -> None:
        connection = self._connect(include_database=False)
        connection.close()

    def practice_database_exists(self) -> bool:
        connection = self._connect(include_database=False)
        cursor = connection.cursor()
        try:
            cursor.execute("SHOW DATABASES LIKE %s", (self.config.database,))
            return cursor.fetchone() is not None
        finally:
            cursor.close()
            connection.close()

    def recreate_practice_database(self) -> None:
        connection = self._connect(include_database=False)
        cursor = connection.cursor()
        try:
            for statement in build_schema_sql(self.config.database):
                cursor.execute(statement)
            for statement in build_seed_sql(self.config.database):
                cursor.execute(statement)
        except MySQLError as exc:  # pragma: no cover - requires MySQL server
            raise DatabaseConnectionError(f"練習DBの初期化に失敗しました: {exc}") from exc
        finally:
            cursor.close()
            connection.close()

    def execute_query(self, sql: str) -> list[tuple[Any, ...]]:
        connection = self._connect(include_database=True)
        cursor = connection.cursor()
        try:
            cursor.execute(sql)
            return list(cursor.fetchall())
        except MySQLError as exc:  # pragma: no cover - requires MySQL server
            raise DatabaseConnectionError(f"SQLの実行に失敗しました: {exc}") from exc
        finally:
            cursor.close()
            connection.close()
