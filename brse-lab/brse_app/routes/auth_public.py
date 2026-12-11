"""HTTP endpoints for auth public. Return a response tuple or None when unmatched."""

import hmac
import os
import secrets
import time

from brse_app import config
from brse_app.security import digest, password_hash, password_matches
from brse_app.services import audit, issue_otp, now
from brse_app.validation import ApiError, email_value, new_password, require, string


def handle(request, db, path, q, user=None):
    method = request.command
    if path == "/api/config" and method == "GET":
        return 200, {
            "application": "brse-lab",
            "curriculum": "brse-plan-v2",
            "environment": config.ENV,
            "db_engine": config.DB_ENGINE,
            "database": (
                os.getenv("DB_NAME", "brse_lab")
                if config.DB_ENGINE == "mariadb"
                else str(config.DB)
            ),
            "session_minutes": config.SESSION_MINUTES,
            "otp_seconds": config.OTP_SECONDS,
            "simulation": True,
        }

    if path == "/api/auth/register" and method == "POST":
        request.rate("register", 20)
        d = request.body()
        email = email_value(d.get("email"))
        password = new_password(d.get("password"))
        uid = db.execute(
            "INSERT INTO users(email,name,password_hash,role,created_at) VALUES(?,?,?,?,?)",
            (
                email,
                string(d.get("name"), "Họ tên", 2, 80),
                password_hash(password),
                "viewer",
                now(),
            ),
        ).lastrowid
        db.execute("INSERT INTO profiles(user_id) VALUES(?)", (uid,))
        issue_otp(db, {"id": uid, "email": email}, "verify")
        return 201, {
            "message": "Đã đăng ký. Mở hộp thư demo để lấy OTP xác thực; tài khoản mới có quyền viewer."
        }

    if path in ("/api/auth/forgot", "/api/auth/resend") and method == "POST":
        d = request.body()
        email = email_value(d.get("email"))
        request.rate("otp:" + email, 3)
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        purpose = "reset" if path.endswith("forgot") else "verify"
        if user and (purpose == "reset" or not user["verified"]):
            issue_otp(db, user, purpose)
        return 200, {
            "message": "Nếu tài khoản phù hợp tồn tại, mã đã được gửi vào hộp thư demo."
        }

    if path in ("/api/auth/verify", "/api/auth/reset") and method == "POST":
        d = request.body()
        email = email_value(d.get("email"))
        request.rate("check:" + email, 15)
        purpose = "reset" if path.endswith("reset") else "verify"
        password = new_password(d.get("password")) if purpose == "reset" else None
        otp = db.execute(
            "SELECT o.* FROM otps o JOIN users u ON u.id=o.user_id WHERE u.email=? AND o.purpose=? AND o.used=0 ORDER BY o.id DESC LIMIT 1",
            (email, purpose),
        ).fetchone()
        require(
            otp and otp["expires_at"] > time.time() and otp["attempts"] < 5,
            "OTP hết hạn, đã dùng hoặc đã sai 5 lần.",
        )
        db.execute("UPDATE otps SET attempts=attempts+1 WHERE id=?", (otp["id"],))
        if not hmac.compare_digest(otp["code_hash"], digest(str(d.get("code", "")))):
            db.commit()  # Failed attempts must survive rollback in the error handler.
            raise ApiError(400, "OTP không đúng.")
        db.execute("UPDATE otps SET used=1 WHERE id=?", (otp["id"],))
        if purpose == "verify":
            db.execute("UPDATE users SET verified=1 WHERE id=?", (otp["user_id"],))
        else:
            db.execute(
                "UPDATE users SET password_hash=? WHERE id=?",
                (password_hash(password), otp["user_id"]),
            )
            db.execute("DELETE FROM sessions WHERE user_id=?", (otp["user_id"],))
        return 200, {
            "message": (
                "Xác thực thành công."
                if purpose == "verify"
                else "Đã đổi mật khẩu và thu hồi mọi phiên cũ."
            )
        }

    if path in ("/api/auth/login", "/api/auth/token") and method == "POST":
        d = request.body()
        email = email_value(d.get("email"))
        request.rate("login:" + email)
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        require(
            user
            and password_matches(str(d.get("password", "")), user["password_hash"]),
            "Email hoặc mật khẩu không đúng.",
            401,
        )
        require(
            not user["is_locked"],
            "Tài khoản đang bị khóa. Liên hệ người quản trị.",
            403,
        )
        require(user["verified"], "Cần xác thực OTP trước khi đăng nhập.", 403)
        token = secrets.token_urlsafe(32)
        db.execute(
            "INSERT INTO sessions VALUES(?,?,?)",
            (digest(token), user["id"], time.time() + config.SESSION_MINUTES * 60),
        )
        audit(db, user, "login", "users", user["id"])
        if path.endswith("/token"):
            return 200, {
                "access_token": token,
                "token_type": "Bearer",
                "expires_in": config.SESSION_MINUTES * 60,
                "message": "Token dành cho bài tập Postman. Không chia sẻ token trong ảnh/log.",
            }
        return (
            200,
            {"message": "Đăng nhập thành công."},
            "application/json; charset=utf-8",
            {
                "Set-Cookie": f"session={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age={config.SESSION_MINUTES*60}"
            },
        )

    if path == "/api/demo/inbox" and method == "GET":
        # Intentionally public on loopback for OTP practice; not a real delivery service.
        email = email_value(q.get("email"))
        return 200, {
            "simulation": True,
            "items": [
                dict(r)
                for r in db.execute(
                    "SELECT id,channel,subject,body,status,created_at FROM notifications WHERE recipient=? ORDER BY id DESC LIMIT 20",
                    (email,),
                )
            ],
        }
