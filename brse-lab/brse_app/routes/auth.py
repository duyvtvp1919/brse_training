"""HTTP endpoints for auth. Return a response tuple or None when unmatched."""

from brse_app.security import digest


def handle(request, db, path, q, user=None):
    method = request.command
    if path == "/api/auth/me" and method == "GET":
        return 200, user

    if path == "/api/auth/logout" and method == "POST":
        db.execute(
            "DELETE FROM sessions WHERE token_hash=?",
            (digest(request.session_token()),),
        )
        return (
            200,
            {"message": "Đã đăng xuất."},
            "application/json; charset=utf-8",
            {"Set-Cookie": "session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0"},
        )
