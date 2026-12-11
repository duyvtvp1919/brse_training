"""HTTP endpoints for spreadsheets. Return a response tuple or None when unmatched."""

import zipfile
from io import BytesIO

from brse_app.services import audit, now
from brse_app.validation import ApiError, product_values, require


def handle(request, db, path, q, user=None):
    method = request.command
    if path in ("/api/products/export", "/api/products/template") and method == "GET":
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = "Products"
        ws.append(["sku", "name", "category_id", "price", "stock"])
        rows = (
            [("NEW-001", "Sản phẩm mới", 1, 100000, 10)]
            if path.endswith("template")
            else db.execute(
                "SELECT sku,name,category_id,price,stock FROM products WHERE is_deleted=0 ORDER BY id"
            ).fetchall()
        )
        for row in rows:
            ws.append(list(row))
            for cell in ws[ws.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"  # Never export formulas from user input.
        stream = BytesIO()
        wb.save(stream)
        return (
            200,
            stream.getvalue(),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            {"Content-Disposition": 'attachment; filename="products.xlsx"'},
        )

    if path == "/api/products/import" and method == "POST":
        request.user(db, ["admin", "editor"])
        d = request.body()
        raw = request.decode_file(d)
        require(
            str(d.get("name", "")).lower().endswith(".xlsx"),
            "Chỉ nhận file .xlsx.",
            415,
        )
        require(len(raw) <= 2 * 1024 * 1024, "Excel tối đa 2 MB.", 413)
        from openpyxl import load_workbook

        try:
            with zipfile.ZipFile(BytesIO(raw)) as archive:
                require(
                    sum(f.file_size for f in archive.infolist()) <= 15 * 1024 * 1024,
                    "Nội dung giải nén quá lớn.",
                    413,
                )
            wb = load_workbook(BytesIO(raw), read_only=True, data_only=False)
            rows = list(wb.active.iter_rows(values_only=True))
            wb.close()
        except ApiError:
            raise
        except Exception:
            raise ApiError(400, "File Excel hỏng hoặc không đúng định dạng.")
        headers = ["sku", "name", "category_id", "price", "stock"]
        require(
            rows and list(rows[0]) == headers, "Header phải đúng: " + ", ".join(headers)
        )
        require(1 < len(rows) <= 501, "Cần 1–500 dòng dữ liệu.")
        valid = []
        errors = []
        seen = set()
        for i, row in enumerate(rows[1:], 2):
            try:
                require(
                    not any(isinstance(v, str) and v.startswith("=") for v in row),
                    "Không nhận công thức Excel.",
                )
                vals = product_values(dict(zip(headers, row)), db)
                require(
                    vals[0] not in seen
                    and not db.execute(
                        "SELECT 1 FROM products WHERE sku=?", (vals[0],)
                    ).fetchone(),
                    "SKU đã tồn tại (kể cả thùng rác).",
                )
                seen.add(vals[0])
                valid.append(vals)
            except ApiError as e:
                errors.append({"row": i, "error": e.message})
        require(
            not errors,
            "Import bị hủy toàn bộ; sửa các dòng lỗi rồi thử lại.",
            422,
            errors,
        )
        for vals in valid:
            db.execute(
                "INSERT INTO products(sku,name,category_id,price,stock,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",
                vals + (now(), now()),
            )
        audit(db, user, "import", "products", detail=str(len(valid)))
        return 201, {"message": f"Đã nhập {len(valid)} sản phẩm.", "count": len(valid)}
