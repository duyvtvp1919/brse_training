"""HTTP endpoints for files. Return a response tuple or None when unmatched."""

import re
import secrets
from pathlib import Path

from brse_app import config
from brse_app.services import audit, now
from brse_app.validation import integer, require, string


def handle(request, db, path, q, user=None):
    method = request.command
    if path == "/api/files" and method == "GET":
        return 200, [
            dict(r)
            for r in db.execute(
                "SELECT f.*,p.name AS product_name FROM files f JOIN products p ON p.id=f.product_id ORDER BY f.id DESC"
            )
        ]

    if path == "/api/files" and method == "POST":
        request.user(db, ["admin", "editor"])
        d = request.body()
        pid = integer(d.get("product_id"), "Sản phẩm", 1)
        require(
            db.execute(
                "SELECT 1 FROM products WHERE id=? AND is_deleted=0", (pid,)
            ).fetchone(),
            "Sản phẩm không khả dụng.",
            404,
        )
        name = string(d.get("name"), "Tên file", 1, 120)
        raw = request.decode_file(d)
        require(len(raw) <= 2 * 1024 * 1024, "Ảnh tối đa 2 MB.", 413)
        png = raw.startswith(b"\x89PNG\r\n\x1a\n")
        jpeg = raw.startswith(b"\xff\xd8\xff")
        require(
            (png and name.lower().endswith(".png"))
            or (jpeg and name.lower().endswith((".jpg", ".jpeg"))),
            "Chỉ nhận PNG/JPEG có chữ ký file phù hợp.",
            415,
        )
        mime = "image/png" if png else "image/jpeg"
        stored = secrets.token_hex(16) + (".png" if png else ".jpg")
        (config.UPLOADS / stored).write_bytes(raw)
        try:
            fid = db.execute(
                "INSERT INTO files(product_id,original_name,stored_name,mime,size,uploader_id,created_at) VALUES(?,?,?,?,?,?,?)",
                (pid, name, stored, mime, len(raw), user["id"], now()),
            ).lastrowid
        except Exception:
            (config.UPLOADS / stored).unlink(missing_ok=True)
            raise
        audit(db, user, "upload", "files", fid)
        return 201, {"id": fid, "message": "Đã tải ảnh lên."}

    if re.fullmatch(r"/api/files/\d+", path):
        fid = int(path.split("/")[-1])
        f = db.execute("SELECT * FROM files WHERE id=?", (fid,)).fetchone()
        require(f, "Không tìm thấy file.", 404)
        if method == "GET":
            headers = (
                {
                    "Content-Disposition": 'attachment; filename="image'
                    + Path(f["stored_name"]).suffix
                    + '"'
                }
                if q.get("download")
                else {}
            )
            return (
                200,
                (config.UPLOADS / f["stored_name"]).read_bytes(),
                f["mime"],
                headers,
            )
        if method == "DELETE":
            request.user(db, ["admin", "editor"])
            db.execute("DELETE FROM files WHERE id=?", (fid,))
            audit(db, user, "delete", "files", fid)
            db.commit()
            (config.UPLOADS / f["stored_name"]).unlink(missing_ok=True)
            return 200, {"message": "Đã xóa file."}
