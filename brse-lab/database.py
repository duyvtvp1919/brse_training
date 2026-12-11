"""Small DB-API adapter: MariaDB for the course, SQLite for offline fallback."""

import os
import sqlite3
from datetime import date, datetime, timezone
from decimal import Decimal


def normalize(value):
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    if isinstance(value, datetime):
        return value.replace(tzinfo=timezone.utc).isoformat(timespec="seconds")
    if isinstance(value, date):
        return value.isoformat()
    return value


class Row:
    def __init__(self, columns, values):
        self.columns, self.values = columns, tuple(normalize(v) for v in values)

    def keys(self):
        return self.columns

    def __getitem__(self, key):
        return self.values[key if isinstance(key, int) else self.columns.index(key)]

    def __iter__(self):
        return iter(self.values)


class Cursor:
    def __init__(self, cursor):
        self.cursor = cursor
        self.description = cursor.description
        self.lastrowid, self.rowcount = cursor.lastrowid, cursor.rowcount
        self.columns = [c[0] for c in cursor.description] if cursor.description else []

    def wrap(self, row):
        return None if row is None else Row(self.columns, row)

    def fetchone(self):
        return self.wrap(self.cursor.fetchone())

    def fetchall(self):
        return [self.wrap(r) for r in self.cursor.fetchall()]

    def fetchmany(self, n):
        return [self.wrap(r) for r in self.cursor.fetchmany(n)]

    def __iter__(self):
        return iter(self.fetchall())


class MariaConnection:
    def __init__(self, readonly=False):
        import pymysql

        prefix = "DB_READONLY_" if readonly else "DB_"
        self.connection = pymysql.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3307")),
            user=os.getenv(prefix + "USER", "brse_reader" if readonly else "brse_app"),
            password=os.environ[prefix + "PASSWORD"],
            database=os.getenv("DB_NAME", "brse_lab"),
            charset="utf8mb4",
            autocommit=False,
            connect_timeout=5,
            read_timeout=15,
            init_command="SET time_zone = '+00:00'",
        )
        self.locked = False
        if readonly:
            self.execute("SET SESSION max_statement_time=1")
            self.execute("SET SESSION sql_select_limit=201")
            self.execute("SET SESSION TRANSACTION READ ONLY")

    def execute(self, sql, params=()):
        import pymysql

        if sql == "BEGIN IMMEDIATE":
            # A shared named lock retains the small demo's serial write semantics.
            row = self.execute(
                "SELECT GET_LOCK(CONCAT(DATABASE(), ':brse-write'), 10)"
            ).fetchone()
            if row[0] != 1:
                raise sqlite3.OperationalError("Write lock timed out")
            self.locked = True
            self.connection.begin()
            return self.execute("SELECT 1")
        sql = sql.replace("INSERT OR IGNORE INTO", "INSERT IGNORE INTO")
        if params:
            sql = sql.replace("%", "%%").replace("?", "%s")
        cursor = self.connection.cursor()
        try:
            cursor.execute(sql, params if params else None)
        except pymysql.IntegrityError as e:
            raise sqlite3.IntegrityError(str(e)) from e
        except pymysql.MySQLError as e:
            raise sqlite3.OperationalError(str(e)) from e
        return Cursor(cursor)

    def executescript(self, script):
        for statement in script.split(";"):
            if statement.strip():
                self.execute(statement)

    def release(self):
        if self.locked:
            self.execute("SELECT RELEASE_LOCK(CONCAT(DATABASE(), ':brse-write'))")
            self.locked = False

    def commit(self):
        self.connection.commit()
        self.release()

    def rollback(self):
        self.connection.rollback()
        self.release()

    def close(self):
        self.connection.close()

    def __enter__(self):
        return self

    def __exit__(self, kind, value, tb):
        try:
            self.rollback() if kind else self.commit()
        finally:
            self.close()
