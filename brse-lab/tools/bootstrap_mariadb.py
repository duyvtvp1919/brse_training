"""Initialize a separate MariaDB and copy existing SQLite records once, preserving IDs."""

import os
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pymysql

import server
from database import MariaConnection

settings = dict(
    line.split("=", 1)
    for line in (server.config.ROOT / "data/mariadb.env")
    .read_text(encoding="utf-8")
    .splitlines()
    if "=" in line
)
tables = [
    "users",
    "profiles",
    "categories",
    "products",
    "orders",
    "order_items",
    "files",
    "notifications",
    "sessions",
    "otps",
    "audit_logs",
    "practice_entries",
]
schema = (server.config.ROOT / "schema-mariadb.sql").read_text(encoding="utf-8")
report = []
with MariaConnection() as target:
    target.executescript(schema)
    if target.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
        print(
            "MariaDB already contains users; preserving existing data, no import performed."
        )
    elif server.config.DB.exists():
        source = sqlite3.connect(server.config.DB)
        source.row_factory = sqlite3.Row
        backup_dir = server.config.ROOT / "data/backups"
        backup_dir.mkdir(exist_ok=True)
        backup_file = backup_dir / (
            "before-mariadb-"
            + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
            + ".sqlite3"
        )
        with sqlite3.connect(backup_file) as backup:
            source.backup(backup)
        existing = {
            r[0]
            for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        for table in tables:
            if table not in existing:
                continue
            rows = source.execute("SELECT * FROM " + table).fetchall()
            for row in rows:
                columns = list(row.keys())
                values = list(row)
                for i, column in enumerate(columns):
                    if column in ("created_at", "updated_at") and isinstance(
                        values[i], str
                    ):
                        values[i] = (
                            datetime.fromisoformat(values[i])
                            .astimezone(timezone.utc)
                            .strftime("%Y-%m-%d %H:%M:%S")
                        )
                target.execute(
                    "INSERT INTO "
                    + table
                    + " ("
                    + ",".join("`" + c + "`" for c in columns)
                    + ") VALUES ("
                    + ",".join("?" for _ in columns)
                    + ")",
                    values,
                )
            count = target.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]
            if count != len(rows):
                raise RuntimeError("Migration count mismatch: " + table)
            report.append({"table": table, "source": len(rows), "target": count})
        source.close()
        print(
            "SQLite copied with IDs preserved; original file and uploads unchanged. Backup created."
        )
with pymysql.connect(
    host="127.0.0.1",
    port=3307,
    user="root",
    password=settings["MARIADB_ROOT_PASSWORD"],
    autocommit=True,
) as root:
    with root.cursor() as cursor:
        cursor.execute(
            "CREATE USER IF NOT EXISTS brse_reader@'%%' IDENTIFIED BY %s",
            (settings["BRSE_READER_PASSWORD"],),
        )
        for table in [
            "profiles",
            "categories",
            "products",
            "orders",
            "order_items",
            "files",
        ]:
            cursor.execute("GRANT SELECT ON brse_lab." + table + " TO brse_reader@'%'")
        cursor.execute(
            "CREATE OR REPLACE VIEW brse_lab.users_public AS SELECT id,email,name,role,verified,is_locked,created_at FROM brse_lab.users"
        )
        cursor.execute("GRANT SELECT ON brse_lab.users_public TO brse_reader@'%'")
        cursor.execute(
            "GRANT USAGE ON *.* TO brse_reader@'%' WITH MAX_STATEMENT_TIME 2"
        )
import json

(server.config.ROOT / "data/migration-report.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(
    "Read-only DBeaver user configured; no access to password hashes, tokens or OTPs."
)
print("Migration counts:", report)
