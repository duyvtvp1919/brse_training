"""HTTP endpoints for lab. Return a response tuple or None when unmatched."""

import json
import os
import re
import sqlite3
import time

from brse_app import config
from brse_app.security import digest
from brse_app.validation import ApiError, product_values, require, string


def handle(request, db, path, q, user=None):
    method = request.command
    if path == "/api/lab/sql" and method == "POST":
        request.user(db, ["admin", "editor"])
        d = request.body()
        sql = string(d.get("sql"), "SQL", 1, 5000)
        require(re.match(r"^SELECT\b", sql, re.I), "Chỉ cho phép SELECT ở phòng SQL.")
        if config.DB_ENGINE == "mariadb":
            from database import MariaConnection

            try:
                with MariaConnection(readonly=True) as reader:
                    cursor = reader.execute(sql)
                    cols = [c[0] for c in cursor.description]
                    rows = cursor.fetchmany(201)
                    return 200, {
                        "engine": "mariadb",
                        "columns": cols,
                        "rows": [list(r) for r in rows[:200]],
                        "truncated": len(rows) > 200,
                    }
            except sqlite3.Error as error:
                raise ApiError(400, "MariaDB: " + str(error))
        allowed = {"products", "categories", "orders", "order_items", "profiles"}

        def auth(action, arg1, arg2, *_):
            if action == sqlite3.SQLITE_READ:
                return sqlite3.SQLITE_OK if arg1 in allowed else sqlite3.SQLITE_DENY
            if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION):
                return (
                    sqlite3.SQLITE_DENY
                    if arg2 in ("load_extension", "readfile", "writefile")
                    else sqlite3.SQLITE_OK
                )
            return sqlite3.SQLITE_DENY

        db.set_authorizer(auth)
        deadline = time.monotonic() + 1
        db.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)
        try:
            cursor = db.execute(sql)
            cols = [c[0] for c in cursor.description]
            rows = cursor.fetchmany(201)
            return 200, {
                "columns": cols,
                "rows": [list(r) for r in rows[:200]],
                "truncated": len(rows) > 200,
            }
        except sqlite3.Error as e:
            raise ApiError(400, "SQL: " + str(e))
        finally:
            db.set_authorizer(None)
            db.set_progress_handler(None, 0)

    if path == "/api/lab/error" and method == "GET":
        request.user(db, ["admin", "editor"])
        code = q.get("code", "500")
        require(
            code
            in (
                "400",
                "401",
                "403",
                "404",
                "409",
                "413",
                "415",
                "422",
                "429",
                "500",
                "503",
            ),
            "Mã lỗi không hỗ trợ.",
        )
        raise ApiError(
            int(code),
            f"Lỗi {code} được chủ động tạo cho bài tập; không làm thay đổi dữ liệu.",
        )

    if path == "/api/lab/expire" and method == "POST":
        db.execute(
            "UPDATE sessions SET expires_at=0 WHERE token_hash=?",
            (digest(request.session_token()),),
        )
        return 200, {"message": "Phiên hiện tại đã hết hạn; gọi lại API để thấy 401."}

    if path == "/api/lab/connection" and method == "GET":
        request.user(db, ["admin", "editor"])
        return 200, {
            "engine": config.DB_ENGINE,
            "host": os.getenv("DB_HOST", "127.0.0.1"),
            "port": int(os.getenv("DB_PORT", "3307")),
            "database": os.getenv("DB_NAME", "brse_lab"),
            "username": os.getenv("DB_READONLY_USER", "brse_reader"),
            "permission": "SELECT only",
            "credentials_file": "data/dbeaver-connection.txt (trên máy chạy server)",
            "note": "127.0.0.1 ở đây là máy chạy MariaDB; database không mở qua LAN.",
        }

    if path == "/api/lab/postman" and method == "GET":
        collection = json.loads(
            (config.ROOT / "docs/brse-lab.postman_collection.json").read_text(
                encoding="utf-8"
            )
        )
        for variable in collection.get("variable", []):
            if variable["key"] == "baseUrl":
                variable["value"] = "http://" + request.headers["Host"]
        return (
            200,
            collection,
            "application/json; charset=utf-8",
            {
                "Content-Disposition": 'attachment; filename="brse-lab.postman_collection.json"'
            },
        )

    if path == "/api/lab/source" and method == "GET":
        # Resolve actual functions, so moving or formatting source cannot break the lesson.
        import inspect
        from pathlib import Path

        from brse_app.routes.orders import create_order

        sections = {
            "validation": product_values,
            "order": create_order,
            "auth": type(request).user,
        }
        require(q.get("part") in sections, "Chọn validation, order hoặc auth.")
        function = sections[q["part"]]
        code, start = inspect.getsourcelines(function)
        filename = (
            Path(inspect.getsourcefile(function)).relative_to(config.ROOT).as_posix()
        )
        return 200, {
            "file": filename,
            "start_line": start,
            "code": "".join(code).rstrip(),
            "part": q["part"],
        }
