"""HTTP endpoints for practice. Return a response tuple or None when unmatched."""

import json
import re

from brse_app.services import audit, now
from brse_app.validation import integer, practice_values, require


def handle(request, db, path, q, user=None):
    method = request.command
    if path == "/api/practice" and method == "GET":
        condition = " WHERE user_id=?" if user["role"] != "admin" else ""
        rows = [
            dict(r)
            for r in db.execute(
                "SELECT * FROM practice_entries" + condition + " ORDER BY id DESC",
                (user["id"],) if condition else (),
            )
        ]
        for row in rows:
            row["payload"] = json.loads(row["payload"])
        return 200, rows

    if path == "/api/practice" and method == "POST":
        d = request.body()
        kind, title, payload = practice_values(d)
        eid = db.execute(
            "INSERT INTO practice_entries(user_id,kind,title,payload,created_at,updated_at) VALUES(?,?,?,?,?,?)",
            (user["id"], kind, title, payload, now(), now()),
        ).lastrowid
        audit(db, user, "create", "practice_entries", eid)
        return 201, {
            "id": eid,
            "version": 1,
            "message": "Đã lưu bài thực hành vào database.",
        }

    if re.fullmatch(r"/api/practice/\d+", path):
        eid = int(path.split("/")[-1])
        entry = db.execute(
            "SELECT * FROM practice_entries WHERE id=?", (eid,)
        ).fetchone()
        require(entry, "Không tìm thấy bài thực hành.", 404)
        require(
            entry["user_id"] == user["id"] or user["role"] == "admin",
            "Không có quyền với bài thực hành này.",
            403,
        )
        if method == "PUT":
            d = request.body()
            kind, title, payload = practice_values(d)
            require(
                integer(d.get("version"), "Version", 1) == entry["version"],
                "Bài đã thay đổi; tải lại trước khi lưu.",
                409,
            )
            db.execute(
                "UPDATE practice_entries SET kind=?,title=?,payload=?,version=version+1,updated_at=? WHERE id=?",
                (kind, title, payload, now(), eid),
            )
            audit(db, user, "update", "practice_entries", eid)
            return 200, {
                "id": eid,
                "version": entry["version"] + 1,
                "message": "Đã cập nhật bài thực hành.",
            }
        if method == "DELETE":
            db.execute("DELETE FROM practice_entries WHERE id=?", (eid,))
            audit(db, user, "delete", "practice_entries", eid)
            return 200, {"message": "Đã xóa bài thực hành."}
