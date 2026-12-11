"""HTTP endpoints for users. Return a response tuple or None when unmatched."""

import re

from brse_app.services import audit
from brse_app.validation import require


def handle(request, db, path, q, user=None):
    method = request.command
    if path == "/api/users" and method == "GET":
        request.user(db, ["admin"])
        return 200, [
            dict(r)
            for r in db.execute(
                "SELECT id,email,name,role,verified,is_locked FROM users"
            )
        ]

    if re.fullmatch(r"/api/users/\d+/lock", path) and method == "PUT":
        request.user(db, ["admin"])
        uid = int(path.split("/")[3])
        d = request.body()
        require(uid != user["id"], "Không khóa tài khoản của chính mình.")
        require(type(d.get("locked")) is bool, "locked phải là true hoặc false.")
        require(
            db.execute("SELECT 1 FROM users WHERE id=?", (uid,)).fetchone(),
            "Không có người dùng.",
            404,
        )
        db.execute("UPDATE users SET is_locked=? WHERE id=?", (int(d["locked"]), uid))
        if d["locked"]:
            db.execute("DELETE FROM sessions WHERE user_id=?", (uid,))
        audit(db, user, "lock" if d["locked"] else "unlock", "users", uid)
        return 200, {
            "message": (
                "Đã khóa tài khoản và thu hồi phiên."
                if d["locked"]
                else "Đã mở khóa tài khoản."
            )
        }

    if re.fullmatch(r"/api/users/\d+/role", path) and method == "PUT":
        request.user(db, ["admin"])
        uid = int(path.split("/")[3])
        d = request.body()
        require(uid != user["id"], "Không đổi vai trò của chính mình trong demo.")
        require(d.get("role") in ("admin", "editor", "viewer"), "Vai trò không hợp lệ.")
        require(
            db.execute("SELECT 1 FROM users WHERE id=?", (uid,)).fetchone(),
            "Không có người dùng.",
            404,
        )
        db.execute("UPDATE users SET role=? WHERE id=?", (d["role"], uid))
        audit(db, user, "change_role", "users", uid, d["role"])
        return 200, {"message": "Đã cập nhật quyền; có hiệu lực ngay."}
