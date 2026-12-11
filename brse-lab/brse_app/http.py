"""HTTP transport, host/origin guards, sessions and transaction boundaries."""

import base64
import json
import mimetypes
import secrets
import socket
import sqlite3
import threading
import time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

from brse_app import config
from brse_app.routes import dispatch
from brse_app.security import digest
from brse_app.services import connect, now
from brse_app.validation import ApiError, require

RATE = {}
RATE_LOCK = threading.Lock()


class LabHTTPServer(ThreadingHTTPServer):
    # Windows SO_REUSEADDR can let two processes bind overlapping addresses.
    # Reserve this port exclusively so requests cannot reach another service.
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class Handler(BaseHTTPRequestHandler):
    server_version = "BrSE-Lab/1.0"

    def log_message(self, fmt, *args):
        # Do not log request query strings (email/OTP may be sensitive).
        print(
            f'{now()} {self.command} {urlsplit(self.path).path} {args[1] if len(args)>1 else ""}'
        )

    def send(self, status, body, mime="application/json; charset=utf-8", headers=None):
        content = (
            json.dumps(body, ensure_ascii=False).encode()
            if mime.startswith("application/json")
            else body
        )
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Request-ID", self.request_id)
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: blob:; connect-src 'self' http://localhost:* http://127.0.0.1:*; frame-ancestors 'none'; base-uri 'self'",
        )
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(content)

    def body(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ApiError(400, "Content-Length không hợp lệ.")
        require(0 < size <= 4 * 1024 * 1024, "Payload rỗng hoặc vượt 4 MB.", 413)
        require(
            self.headers.get("Content-Type", "").split(";")[0] == "application/json",
            "Cần Content-Type: application/json.",
            415,
        )
        try:
            value = json.loads(self.rfile.read(size))
            require(isinstance(value, dict), "JSON phải là object.")
            return value
        except (ValueError, UnicodeDecodeError):
            raise ApiError(400, "JSON không hợp lệ.")

    def rate(self, key, limit=10, window=60):
        with RATE_LOCK:
            current = time.time()
            recent = [x for x in RATE.get(key, []) if x > current - window]
            require(
                len(recent) < limit, "Thao tác quá nhanh; thử lại sau một phút.", 429
            )
            RATE[key] = recent + [current]

    def user(self, db, roles=None):
        token = self.session_token()
        user = db.execute(
            "SELECT u.id,u.email,u.name,u.role,u.verified,u.is_locked FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token_hash=? AND s.expires_at>?",
            (digest(token), time.time()),
        ).fetchone()
        require(user, "Chưa đăng nhập hoặc phiên đã hết hạn.", 401)
        require(
            not user["is_locked"],
            "Tài khoản đang bị khóa. Liên hệ người quản trị.",
            403,
        )
        require(
            not roles or user["role"] in roles,
            "Vai trò hiện tại không có quyền thao tác.",
            403,
        )
        return dict(user)

    def session_token(self):
        authorization = self.headers.get("Authorization", "")
        if authorization:
            require(
                authorization.startswith("Bearer ") and len(authorization) > 7,
                "Authorization phải có dạng Bearer <token>.",
                401,
            )
            return authorization[7:]
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
            token = cookie["session"].value if "session" in cookie else ""
        except Exception:
            token = ""
        return token

    def do_GET(self):
        self.handle_request()

    def do_POST(self):
        self.handle_request()

    def do_PUT(self):
        self.handle_request()

    def do_DELETE(self):
        self.handle_request()

    def do_OPTIONS(self):
        self.handle_request()

    def handle_request(self):
        self.request_id = secrets.token_hex(6)
        db = None
        try:
            host = self.headers.get("Host", "")
            require(
                host.lower()
                in {f"{allowed}:{config.PORT}" for allowed in config.ALLOWED_HOSTS},
                "Host không được phép. Kiểm tra ALLOWED_HOSTS trong .env.",
                403,
            )
            if self.command in ("POST", "PUT", "DELETE"):
                origin = self.headers.get("Origin")
                require(
                    not origin or origin == "http://" + host,
                    "Origin không được phép. Đây là kiểm tra CSRF, không phải lỗi CORS do trình duyệt.",
                    403,
                )
            parsed = urlsplit(self.path)
            path = parsed.path
            q = {k: v[0] for k, v in parse_qs(parsed.query).items()}
            if self.command == "OPTIONS":
                return self.send(204, b"", "text/plain")
            if not path.startswith("/api/"):
                require(self.command == "GET", "Phương thức không được hỗ trợ.", 405)
                relative = "index.html" if path == "/" else unquote(path).lstrip("/")
                file = (config.ROOT / "static" / relative).resolve()
                require(
                    file.is_relative_to((config.ROOT / "static").resolve())
                    and file.is_file(),
                    "Không tìm thấy tài nguyên.",
                    404,
                )
                return self.send(
                    200,
                    file.read_bytes(),
                    mimetypes.guess_type(str(file))[0] or "application/octet-stream",
                )
            db = connect()
            # All mutations serialize so version, stock and OTP checks are atomic.
            if self.command in ("POST", "PUT", "DELETE"):
                db.execute("BEGIN IMMEDIATE")
            result = dispatch(self, db, path, q)
            db.commit()
            if result is not None:
                status, body, *rest = result
                self.send(status, body, *rest)
        except ApiError as exc:
            if db:
                db.rollback()
            self.send(
                exc.status,
                {
                    "error": exc.message,
                    "details": exc.details,
                    "request_id": self.request_id,
                },
            )
        except sqlite3.IntegrityError:
            if db:
                db.rollback()
            self.send(
                409,
                {
                    "error": "Dữ liệu trùng hoặc đang được tham chiếu. Kiểm tra email, SKU và khóa ngoại.",
                    "request_id": self.request_id,
                },
            )
        except Exception:
            if db:
                db.rollback()
            import traceback

            traceback.print_exc()
            self.send(
                500,
                {
                    "error": "Lỗi máy chủ. Ghi lại Request ID và kiểm tra terminal.",
                    "request_id": self.request_id,
                },
            )
        finally:
            if db:
                db.close()

    def decode_file(self, d):
        try:
            raw = base64.b64decode(d.get("content_base64", ""), validate=True)
        except (ValueError, TypeError):
            raise ApiError(400, "Nội dung Base64 không hợp lệ.")
        require(raw, "File rỗng.")
        return raw
