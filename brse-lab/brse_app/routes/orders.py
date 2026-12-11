"""HTTP endpoints for orders. Return a response tuple or None when unmatched."""

import re

from brse_app.services import audit, notify, now
from brse_app.validation import integer, require, string


def handle(request, db, path, q, user=None):
    method = request.command
    if path == "/api/orders" and method == "GET":
        where = " WHERE o.user_id=?" if user["role"] == "viewer" else ""
        rows = [
            dict(r)
            for r in db.execute(
                "SELECT o.*,u.name AS customer FROM orders o JOIN users u ON u.id=o.user_id"
                + where
                + " ORDER BY o.id DESC",
                (user["id"],) if where else (),
            )
        ]
        for row in rows:
            row["items"] = [
                dict(r)
                for r in db.execute(
                    "SELECT * FROM order_items WHERE order_id=?", (row["id"],)
                )
            ]
        return 200, rows

    if path == "/api/orders" and method == "POST":
        return create_order(request, db, user)

    if re.fullmatch(r"/api/orders/\d+", path) and method == "PUT":
        request.user(db, ["admin", "editor"])
        oid = int(path.split("/")[-1])
        d = request.body()
        order = db.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        require(order, "Không có đơn hàng.", 404)
        require(d.get("version") == order["version"], "Đơn hàng đã được cập nhật.", 409)
        require(
            order["status"] == "pending"
            and d.get("status") in ("approved", "rejected"),
            "Chỉ duyệt/từ chối đơn đang chờ.",
            409,
        )
        if d["status"] == "rejected":
            for item in db.execute(
                "SELECT * FROM order_items WHERE order_id=?", (oid,)
            ).fetchall():
                db.execute(
                    "UPDATE products SET stock=stock+?,version=version+1,updated_at=? WHERE id=?",
                    (item["quantity"], now(), item["product_id"]),
                )
        db.execute(
            "UPDATE orders SET status=?,version=version+1 WHERE id=?",
            (d["status"], oid),
        )
        recipient = db.execute(
            "SELECT email FROM users WHERE id=?", (order["user_id"],)
        ).fetchone()[0]
        for channel in ["email", "sms", "push"]:
            notify(
                db,
                order["user_id"],
                recipient,
                channel,
                f"Đơn #{oid}",
                "Trạng thái: " + d["status"] + " (mô phỏng gửi).",
            )
        audit(db, user, d["status"], "orders", oid)
        return 200, {"message": "Đã cập nhật đơn hàng."}


def create_order(request, db, user):
    d = request.body()
    address = string(d.get("shipping_address"), "Địa chỉ giao hàng", 5, 300)
    items = d.get("items")
    require(
        isinstance(items, list) and 1 <= len(items) <= 50,
        "Đơn hàng cần 1–50 dòng sản phẩm.",
    )
    selected = []
    seen = set()
    total = 0
    for item in items:
        require(isinstance(item, dict), "Dòng sản phẩm không hợp lệ.")
        pid = integer(item.get("product_id"), "Mã sản phẩm", 1)
        qty = integer(item.get("quantity"), "Số lượng", 1, 10000)
        require(pid not in seen, "Sản phẩm bị trùng trong đơn.")
        seen.add(pid)
        p = db.execute(
            "SELECT * FROM products WHERE id=? AND is_deleted=0", (pid,)
        ).fetchone()
        require(p, "Sản phẩm không còn khả dụng.", 409)
        require(p["stock"] >= qty, "Không đủ tồn kho: " + p["name"], 409)
        selected.append((p, qty))
        total += p["price"] * qty
    oid = db.execute(
        "INSERT INTO orders(user_id,status,shipping_address,total,created_at) VALUES(?,?,?,?,?)",
        (user["id"], "pending", address, total, now()),
    ).lastrowid
    for p, qty in selected:
        db.execute(
            "INSERT INTO order_items(order_id,product_id,product_name,unit_price,quantity) VALUES(?,?,?,?,?)",
            (oid, p["id"], p["name"], p["price"], qty),
        )
        db.execute(
            "UPDATE products SET stock=stock-?,version=version+1,updated_at=? WHERE id=?",
            (qty, now(), p["id"]),
        )
    audit(db, user, "create", "orders", oid)
    notify(
        db,
        user["id"],
        user["email"],
        "email",
        f"Đơn #{oid} đã tạo",
        f"Tổng tiền {total:,} VND. Đang chờ duyệt; hàng đã được giữ chỗ.",
    )
    return 201, {"id": oid, "total": total, "status": "pending"}
