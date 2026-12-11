"""HTTP endpoints for activity. Return a response tuple or None when unmatched."""


def handle(request, db, path, q, user=None):
    method = request.command
    if path == "/api/notifications" and method == "GET":
        return 200, [
            dict(r)
            for r in db.execute(
                "SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC LIMIT 50",
                (user["id"],),
            )
        ]

    if path == "/api/audit" and method == "GET":
        request.user(db, ["admin"])
        return 200, [
            dict(r)
            for r in db.execute(
                "SELECT a.*,u.email FROM audit_logs a LEFT JOIN users u ON u.id=a.user_id ORDER BY a.id DESC LIMIT 100"
            )
        ]
