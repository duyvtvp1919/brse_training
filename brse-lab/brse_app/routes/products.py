"""HTTP endpoints for products. Return a response tuple or None when unmatched."""

import re

from brse_app.services import audit, now
from brse_app.validation import integer, product_values, require


def handle(request, db, path, q, user=None):
    method = request.command
    if path == "/api/categories" and method == "GET":
        return 200, [dict(r) for r in db.execute("SELECT * FROM categories")]

    if path == "/api/products" and method == "GET":
        clauses = ["p.is_deleted=?"]
        args = [1 if q.get("deleted") == "1" else 0]
        if q.get("search"):
            clauses.append("(p.name LIKE ? OR p.sku LIKE ?)")
            args.extend(["%" + q["search"] + "%"] * 2)
        if q.get("category"):
            require(q["category"].isdigit(), "Danh mục không hợp lệ.")
            clauses.append("p.category_id=?")
            args.append(int(q["category"]))
        if q.get("stock") == "out":
            clauses.append("p.stock=0")
        if q.get("stock") == "available":
            clauses.append("p.stock>0")
        require(
            q.get("page", "1").isdigit() and q.get("size", "5").isdigit(),
            "Phân trang không hợp lệ.",
        )
        page = max(1, int(q.get("page", "1")))
        size = min(50, max(1, int(q.get("size", "5"))))
        sorting = {
            "newest": "p.id DESC",
            "name": "p.name ASC,p.id ASC",
            "price_asc": "p.price ASC,p.id ASC",
            "price_desc": "p.price DESC,p.id ASC",
        }.get(q.get("sort"), "p.id DESC")
        where = " AND ".join(clauses)
        total = db.execute(
            "SELECT count(*) FROM products p WHERE " + where, args
        ).fetchone()[0]
        rows = db.execute(
            "SELECT p.*,c.name AS category_name,(SELECT f.id FROM files f WHERE f.product_id=p.id ORDER BY f.id DESC LIMIT 1) AS image_id FROM products p JOIN categories c ON c.id=p.category_id WHERE "
            + where
            + " ORDER BY "
            + sorting
            + " LIMIT ? OFFSET ?",
            args + [size, (page - 1) * size],
        )
        return 200, {
            "items": [dict(r) for r in rows],
            "total": total,
            "page": page,
            "size": size,
        }

    if path == "/api/products" and method == "POST":
        request.user(db, ["admin", "editor"])
        d = request.body()
        vals = product_values(d, db)
        pid = db.execute(
            "INSERT INTO products(sku,name,category_id,price,stock,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",
            vals + (now(), now()),
        ).lastrowid
        audit(db, user, "create", "products", pid)
        return 201, dict(
            db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
        )

    match = re.fullmatch(r"/api/products/(\d+)(/restore|/hard)?", path)

    if match:
        pid = int(match[1])
        suffix = match[2]
        product = db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
        require(product, "Không tìm thấy sản phẩm.", 404)
        if method == "GET" and not suffix:
            return 200, dict(product)
        request.user(db, ["admin"] if suffix == "/hard" else ["admin", "editor"])
        d = request.body()
        version = integer(d.get("version"), "Version", 1)
        require(
            version == product["version"],
            "Bản ghi đã bị thay đổi. Tải lại trước khi lưu (optimistic locking).",
            409,
        )
        if method == "PUT" and not suffix:
            require(not product["is_deleted"], "Sản phẩm đã bị xóa mềm.", 409)
            vals = product_values(d, db)
            db.execute(
                "UPDATE products SET sku=?,name=?,category_id=?,price=?,stock=?,version=version+1,updated_at=? WHERE id=?",
                vals + (now(), pid),
            )
            audit(db, user, "update", "products", pid)
            return 200, dict(
                db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
            )
        if method == "DELETE" and suffix == "/hard":
            require(product["is_deleted"], "Phải xóa mềm trước khi xóa vĩnh viễn.", 409)
            require(
                not db.execute(
                    "SELECT 1 FROM order_items WHERE product_id=?", (pid,)
                ).fetchone(),
                "Sản phẩm có lịch sử đơn hàng; không được xóa cứng.",
                409,
            )
            require(
                not db.execute(
                    "SELECT 1 FROM files WHERE product_id=?", (pid,)
                ).fetchone(),
                "Hãy xóa ảnh đính kèm trước.",
                409,
            )
            db.execute("DELETE FROM products WHERE id=?", (pid,))
            audit(db, user, "hard_delete", "products", pid)
            return 200, {"message": "Đã xóa vĩnh viễn."}
        if (method == "DELETE" and not suffix) or (
            method == "POST" and suffix == "/restore"
        ):
            deleted = 0 if suffix else 1
            db.execute(
                "UPDATE products SET is_deleted=?,version=version+1,updated_at=? WHERE id=?",
                (deleted, now(), pid),
            )
            audit(db, user, "restore" if suffix else "soft_delete", "products", pid)
            return 200, {
                "message": "Đã khôi phục." if suffix else "Đã chuyển vào thùng rác."
            }
