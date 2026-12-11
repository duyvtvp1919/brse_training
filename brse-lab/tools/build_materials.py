"""Regenerate teaching fixtures and Postman collection (requires openpyxl)."""

import base64
import csv
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SAMPLES = ROOT / "samples"
DOCS.mkdir(exist_ok=True)
SAMPLES.mkdir(exist_ok=True)


def excel(path, headers, rows):
    wb = Workbook()
    ws = wb.active
    ws.title = "Products" if "products" in path.name else "Test cases"
    ws.append(headers)
    for row in rows:
        ws.append(row)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="245BD9")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = min(
            70, max(18, max(len(str(c.value or "")) for c in col) + 2)
        )
    wb.save(path)


excel(
    SAMPLES / "products-valid.xlsx",
    ["sku", "name", "category_id", "price", "stock"],
    [
        ["LAB-X01", "Bàn phím thực hành", 1, 300000, 15],
        ["LAB-X02", "Sổ tay BrSE", 2, 50000, 25],
    ],
)
excel(
    SAMPLES / "products-invalid.xlsx",
    ["sku", "name", "category_id", "price", "stock"],
    [
        ["ROLLBACK-01", "Dòng hợp lệ nhưng phải rollback", 1, 100000, 10],
        ["BAD-PRICE", "Giá âm", 1, -50000, 10],
        ["BAD-CAT", "Danh mục sai", 999, 50000, 1],
    ],
)
(SAMPLES / "product-sample.png").write_bytes(
    base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aCt8AAAAASUVORK5CYII="
    )
)
# A simple vector diagram is source-native, not an image-generation asset.
(SAMPLES / "not-an-image.txt").write_text(
    "This is not a PNG or JPEG. Rename a copy to test signature validation.",
    encoding="utf-8",
)

cases = [
    (
        "TC-A01",
        "AUTH-01",
        "Đăng nhập đúng",
        "Verified user",
        "Login với account mẫu",
        "200; cookie session; /me=200; UI mở tổng quan",
    ),
    (
        "TC-A02",
        "AUTH-01",
        "Mật khẩu sai",
        "Tài khoản tồn tại",
        "Login sai password",
        "401; không có phiên mới",
    ),
    (
        "TC-A03",
        "AUTH-01",
        "Chưa xác thực",
        "Đăng ký mới",
        "Login trước verify",
        "403; không vào hệ thống",
    ),
    (
        "TC-A04",
        "AUTH-03",
        "OTP đúng và dùng lại",
        "Tài khoản mới; lấy mã từ inbox",
        "Verify đúng rồi gọi lại cùng mã",
        "Lần đầu 200; lần sau 400; verified=1",
    ),
    (
        "TC-A05",
        "AUTH-03",
        "OTP hết hạn",
        "OTP_SECONDS=10, restart, xin mã mới",
        "Chờ >10 giây rồi verify",
        "400; verified không thay đổi",
    ),
    (
        "TC-A06",
        "AUTH-03",
        "Sai OTP 5 lần",
        "OTP mới",
        "Nhập sai 5 lần rồi nhập mã đúng",
        "400; mã khóa; cần resend",
    ),
    (
        "TC-A07",
        "AUTH-02",
        "Reset thu hồi phiên",
        "Hai session cùng account",
        "Reset với OTP đúng, gọi /me ở phiên cũ",
        "Reset=200; mọi phiên cũ=401; mã không dùng lại",
    ),
    (
        "TC-A08",
        "AUTH-04",
        "Session hết hạn",
        "Đã login",
        "POST /lab/expire, GET /auth/me",
        "200 rồi 401",
    ),
    (
        "TC-A09",
        "AUTH-05",
        "RBAC viewer",
        "Viewer login",
        "POST /products qua API",
        "403; DB không có dòng mới",
    ),
    (
        "TC-A10",
        "AUTH-03",
        "Resend vô hiệu mã cũ",
        "Có OTP chưa dùng",
        "Resend rồi verify mã cũ",
        "400; chỉ mã mới hợp lệ",
    ),
    (
        "TC-P01",
        "PROD-01",
        "Tạo hợp lệ",
        "Editor",
        "SKU mới; giá=100000, tồn=10",
        "201; version=1; UI/DB đúng",
    ),
    (
        "TC-P02",
        "PROD-01",
        "Validation",
        "Editor",
        "Gửi price=-1 hoặc stock=1.5 trực tiếp API",
        "400; không ghi DB",
    ),
    (
        "TC-P03",
        "PROD-01",
        "SKU trùng",
        "SKU đã tồn tại",
        "Tạo SKU giống hoặc đổi hoa thường",
        "409; không thêm dòng",
    ),
    (
        "TC-P04",
        "PROD-03",
        "Search/filter/page",
        "Có >=12 sản phẩm",
        "Lọc category; chuyển trang; đổi search",
        "total đúng; đổi filter về trang1; empty state khi không khớp",
    ),
    (
        "TC-P05",
        "PROD-02",
        "Sửa đồng thời",
        "2 tab mở cùng version",
        "Tab A lưu; tab B lưu",
        "A=200, B=409; dữ liệu A giữ nguyên",
    ),
    (
        "TC-P06",
        "PROD-04",
        "Xóa mềm/restore",
        "Sản phẩm đang hoạt động",
        "DELETE, GET active/deleted, restore",
        "is_deleted 1 rồi 0; version tăng; active ẩn rồi hiện",
    ),
    (
        "TC-P07",
        "PROD-04",
        "Chặn xóa cứng có tham chiếu",
        "Sản phẩm có order_items, đã xóa mềm",
        "Admin DELETE /hard",
        "409; lịch sử đơn còn nguyên",
    ),
    (
        "TC-P08",
        "PROD-04",
        "Xóa cứng hợp lệ",
        "Admin; sản phẩm xóa mềm, không ảnh/đơn",
        "DELETE /hard",
        "200; GET sau đó 404",
    ),
    (
        "TC-P09",
        "PROD-01",
        "XSS trong tên",
        "Editor",
        "Tên chứa <img src=x onerror=alert(1)>",
        "Hiển thị text; không thực thi JavaScript",
    ),
    (
        "TC-O01",
        "ORDER-01",
        "Đặt đơn snapshot",
        "Sản phẩm giá100000 tồn10",
        "Đặt 2, đổi giá hiện tại thành120000",
        "Đơn=200000; unit_price=100000; tồn=8",
    ),
    (
        "TC-O02",
        "ORDER-01",
        "Rollback nhiều dòng",
        "Một sản phẩm đủ hàng, một thiếu",
        "POST đơn 2 dòng",
        "409; không tạo order/items; tồn cả 2 không đổi",
    ),
    (
        "TC-O03",
        "ORDER-02",
        "Từ chối và hoàn kho",
        "Đơn pending đã giữ2",
        "Reject rồi thử reject lần nữa",
        "Lần1=200 và hoàn2; lần2=409; không hoàn thêm",
    ),
    (
        "TC-O04",
        "ORDER-03",
        "Giới hạn đơn theo owner",
        "Hai viewer khác nhau",
        "GET /orders bằng từng user",
        "Mỗi user chỉ thấy đơn của mình",
    ),
    (
        "TC-F01",
        "FILE-01",
        "Upload/download hợp lệ",
        "Editor; sản phẩm active",
        "Upload PNG mẫu; download",
        "201; metadata đúng; byte tải xuống giống gốc",
    ),
    (
        "TC-F02",
        "FILE-01",
        "Chữ ký không hợp lệ",
        "Editor",
        "Đổi .txt thành .png rồi upload",
        "415 từ API; không có metadata mới",
    ),
    (
        "TC-F03",
        "FILE-01",
        "Vượt 2MB",
        "Editor",
        "Upload ảnh >2MB",
        "UI chặn; API trả413 nếu vượt giới hạn",
    ),
    (
        "TC-F04",
        "FILE-02",
        "Xóa ảnh",
        "Có file đã upload",
        "DELETE file, GET lại",
        "200 rồi404; metadata và file vật lý đã xóa",
    ),
    (
        "TC-X01",
        "EXCEL-01",
        "Import hợp lệ",
        "SKU LAB-X01/X02 chưa có",
        "Import products-valid.xlsx",
        "201 count2; 2 dòng DB",
    ),
    (
        "TC-X02",
        "EXCEL-01",
        "Import atomic",
        "ROLLBACK-01 chưa có",
        "Import products-invalid.xlsx",
        "422; báo dòng3/4; ROLLBACK-01 cũng không có",
    ),
    (
        "TC-X03",
        "EXCEL-01",
        "Import lặp",
        "Đã import file hợp lệ",
        "Import lại file đó",
        "422 do SKU trùng; không tăng số dòng",
    ),
    (
        "TC-X04",
        "EXCEL-02",
        "Export thật",
        "Có sản phẩm hoạt động và xóa mềm",
        "Tải export bằng Excel",
        "Mở được .xlsx; chỉ sản phẩm active; header đúng",
    ),
    (
        "TC-N01",
        "NOTIFY-01",
        "Kênh thông báo",
        "Có đơn pending",
        "Approve/reject và mở thông báo",
        "Có email/sms/push status simulated; không gửi thật",
    ),
    (
        "TC-S01",
        "SQL-01",
        "Read only",
        "Editor",
        "SELECT join rồi thử DELETE",
        "SELECT=200; DELETE=400; DB không bị ghi",
    ),
    (
        "TC-S02",
        "SQL-01",
        "Không đọc bảng xác thực",
        "Editor",
        "SELECT password_hash FROM users",
        "400; không lộ giá trị",
    ),
    (
        "TC-C01",
        "CACHE-01",
        "Cache stale",
        "Đồng bộ cache trước",
        "Đổi giá trên UI rồi đọc cache",
        "Cache vẫn giá cũ, không gọi API; sync cập nhật lại",
    ),
    (
        "TC-D01",
        "DIAG-01",
        "CORS khác origin",
        "Trang 127.0.0.1; server đang chạy",
        "Bấm CORS, xem Console/Network",
        "Request localhost; JS không đọc do thiếu ACAO; phân biệt DNS/network",
    ),
]
cases = [
    case for case in cases if case[0] != "TC-C01"
]  # Mobile/cache is not a required day in the new plan.
cases += [
    (
        "TC-M01",
        "DB-01",
        "MariaDB thật",
        "DB_ENGINE=mariadb",
        "GET /api/config; SELECT VERSION() qua DBeaver",
        "db_engine=mariadb; MariaDB trả phiên bản thực tế",
    ),
    (
        "TC-M02",
        "DB-02",
        "DBeaver read-only",
        "Kết nối brse_reader",
        "SHOW GRANTS; SELECT products",
        "Có SELECT; không có DML/DDL/FILE hay quyền đọc password/token",
    ),
    (
        "TC-M03",
        "DB-03",
        "SQL nâng cao",
        "MariaDB có seed",
        "GROUP BY/HAVING/AVG/DISTINCT/IN/BETWEEN/LEFT JOIN",
        "Query thành công; giải thích kết quả và NULL",
    ),
    (
        "TC-A11",
        "AUTH-06",
        "Bearer token",
        "Editor đã verify",
        "POST /auth/token; dùng Authorization Bearer",
        "Token đúng=200, sai/hết hạn=401; reset/khóa thu hồi token",
    ),
    (
        "TC-A12",
        "AUTH-07",
        "Tài khoản khóa",
        "Admin và viewer",
        "Khóa viewer, thử login, mở khóa",
        "Login khi khóa=403; phiên cũ=401; mở khóa cần login lại",
    ),
    (
        "TC-CODE01",
        "CODE-01",
        "Đọc code thật",
        "Đã login",
        "Mở validation/order/auth; so với server.py",
        "Đúng source/line; nêu input, điều kiện, query và response",
    ),
    (
        "TC-B01",
        "BRSE-01",
        "Clarification",
        "Yêu cầu giả định",
        "Lưu câu hỏi/câu trả lời; reload",
        "Nội dung tồn tại; không giả định đã được khách xác nhận",
    ),
    (
        "TC-B02",
        "BRSE-02",
        "Developer Handover",
        "Yêu cầu đã làm rõ",
        "Lưu rules/exceptions/acceptance/references/owner/next step",
        "Lưu đúng; liên kết mã Q&A/test case",
    ),
    (
        "TC-B03",
        "BRSE-03",
        "Issue severity/priority",
        "Có bằng chứng",
        "Lưu steps,expected,actual,impact,severity,priority,dev_question",
        "Severity/Priority riêng; thiếu bắt buộc bị chặn",
    ),
    (
        "TC-B04",
        "BRSE-04",
        "Regression scope",
        "Có thay đổi giả định",
        "Tạo testcase với preconditions/steps/expected/regression",
        "Lưu phạm vi và lý do; không tự báo test pass",
    ),
    (
        "TC-B05",
        "BRSE-05",
        "Quyền bài thực hành",
        "Hai tài khoản",
        "A tạo bài; B sửa qua API",
        "B=403; admin xem được; version cũ=409",
    ),
]
headers = [
    "ID",
    "Requirement",
    "Tiêu đề",
    "Tiền điều kiện",
    "Bước thực hiện",
    "Kết quả mong đợi",
    "Kết quả thực tế",
    "Pass/Fail",
    "Bằng chứng",
]
rows = [list(c) + ["", "", ""] for c in cases]
with (DOCS / "test-cases.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(headers)
    w.writerows(rows)
excel(DOCS / "test-cases.xlsx", headers, rows)


def request(name, method, path, body=None, test=None):
    r = {
        "name": name,
        "request": {"method": method, "header": [], "url": "{{baseUrl}}" + path},
    }
    if body is not None:
        r["request"]["header"] = [{"key": "Content-Type", "value": "application/json"}]
        r["request"]["body"] = {
            "mode": "raw",
            "raw": json.dumps(body, ensure_ascii=False, indent=2),
            "options": {"raw": {"language": "json"}},
        }
    if test:
        r["event"] = [
            {
                "listen": "test",
                "script": {"type": "text/javascript", "exec": test.split("\n")},
            }
        ]
    return r


product = {
    "sku": "PM-001",
    "name": "Postman product",
    "category_id": 1,
    "price": 100000,
    "stock": 10,
}
save_product = "if (pm.response.code < 300) { const p=pm.response.json(); pm.collectionVariables.set('productId',p.id); pm.collectionVariables.set('productVersion',p.version); }"
items = [
    request("01 Config", "GET", "/api/config"),
    request(
        "02 Login admin (cookie được Postman giữ)",
        "POST",
        "/api/auth/login",
        {"email": "admin@brse.local", "password": "Demo@12345"},
    ),
    request("03 Current user", "GET", "/api/auth/me"),
    request("04 List products", "GET", "/api/products?page=1&size=5&sort=price_asc"),
    request(
        "05 Create product (đổi SKU khi chạy lại)",
        "POST",
        "/api/products",
        product,
        save_product,
    ),
    request(
        "06 Get product and latest version",
        "GET",
        "/api/products/{{productId}}",
        test=save_product,
    ),
    request(
        "07 Update product",
        "PUT",
        "/api/products/{{productId}}",
        {**product, "price": 120000, "version": "{{productVersion}}"},
        save_product,
    ),
    request(
        "08 Soft delete",
        "DELETE",
        "/api/products/{{productId}}",
        {"version": "{{productVersion}}"},
    ),
    request(
        "09 Restore (GET latest version trước)",
        "POST",
        "/api/products/{{productId}}/restore",
        {"version": "{{productVersion}}"},
    ),
    request(
        "10 Hard delete (đã soft delete, admin, không tham chiếu)",
        "DELETE",
        "/api/products/{{productId}}/hard",
        {"version": "{{productVersion}}"},
    ),
    request("11 Categories", "GET", "/api/categories"),
    request(
        "12 Create order",
        "POST",
        "/api/orders",
        {
            "shipping_address": "Hà Nội, Việt Nam",
            "items": [{"product_id": "{{productId}}", "quantity": 1}],
        },
        "if(pm.response.code===201){pm.collectionVariables.set('orderId',pm.response.json().id);}",
    ),
    request("13 List orders (xem version)", "GET", "/api/orders"),
    request(
        "14 Approve order",
        "PUT",
        "/api/orders/{{orderId}}",
        {"status": "approved", "version": 1},
    ),
    request("15 Files", "GET", "/api/files"),
    request(
        "16 Upload PNG sample",
        "POST",
        "/api/files",
        {
            "product_id": "{{productId}}",
            "name": "sample.png",
            "content_base64": base64.b64encode(
                (SAMPLES / "product-sample.png").read_bytes()
            ).decode(),
        },
    ),
    request("17 Download file (đặt fileId)", "GET", "/api/files/{{fileId}}?download=1"),
    request("18 Delete file", "DELETE", "/api/files/{{fileId}}"),
    request("19 Excel template", "GET", "/api/products/template"),
    request("20 Export Excel", "GET", "/api/products/export"),
    request(
        "21 Import Excel sample (chỉ tạo mới)",
        "POST",
        "/api/products/import",
        {
            "name": "products-valid.xlsx",
            "content_base64": base64.b64encode(
                (SAMPLES / "products-valid.xlsx").read_bytes()
            ).decode(),
        },
    ),
    request(
        "22 SQL query",
        "POST",
        "/api/lab/sql",
        {
            "sql": "SELECT id,sku,name,stock,version FROM products ORDER BY id DESC LIMIT 10"
        },
    ),
    request("23 Controlled 500", "GET", "/api/lab/error?code=500"),
    request("24 Notifications", "GET", "/api/notifications"),
    request("25 Users", "GET", "/api/users"),
    request("26 Audit log", "GET", "/api/audit"),
    request(
        "27 Register learner",
        "POST",
        "/api/auth/register",
        {
            "email": "postman@example.test",
            "name": "Postman learner",
            "password": "Practice123",
        },
    ),
    request(
        "28 Read simulated OTP inbox",
        "GET",
        "/api/demo/inbox?email=postman@example.test",
    ),
    request(
        "29 Verify OTP (đặt otp)",
        "POST",
        "/api/auth/verify",
        {"email": "postman@example.test", "code": "{{otp}}"},
    ),
    request(
        "30 Resend OTP", "POST", "/api/auth/resend", {"email": "postman@example.test"}
    ),
    request(
        "31 Forgot password",
        "POST",
        "/api/auth/forgot",
        {"email": "postman@example.test"},
    ),
    request(
        "32 Reset password (lấy OTP reset mới)",
        "POST",
        "/api/auth/reset",
        {"email": "postman@example.test", "code": "{{otp}}", "password": "Changed123"},
    ),
    request("33 Expire current session", "POST", "/api/lab/expire", {}),
    request("34 Logout", "POST", "/api/auth/logout", {}),
]
# Numeric Postman variables must be unquoted in JSON payloads.
for item in items:
    if "body" in item["request"]:
        raw = item["request"]["body"]["raw"]
        for key in ("productId", "productVersion"):
            raw = raw.replace('"{{' + key + '}}"', "{{" + key + "}}")
        item["request"]["body"]["raw"] = raw
collection = {
    "info": {
        "name": "BrSE Lab — Local Practice",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        "description": "Không Run All. Chạy từng request theo bài tập. Login trước. GET product để làm mới version trước update/delete/restore. Dùng dữ liệu giả. Upload/Excel trả binary khi download.",
    },
    "variable": [
        {"key": k, "value": v}
        for k, v in [
            ("baseUrl", "http://127.0.0.1:8765"),
            ("productId", "1"),
            ("productVersion", "1"),
            ("orderId", "1"),
            ("fileId", "1"),
            ("otp", "000000"),
        ]
    ],
    "item": items,
}
collection["variable"].append({"key": "accessToken", "value": ""})
token_login = request(
    "Token login — ngay 4",
    "POST",
    "/api/auth/token",
    {"email": "editor@brse.local", "password": "Demo@12345"},
    "if(pm.response.code===200){pm.collectionVariables.set('accessToken',pm.response.json().access_token);}",
)
token_me = request("Bearer — current user", "GET", "/api/auth/me")
token_me["request"]["auth"] = {
    "type": "bearer",
    "bearer": [{"key": "token", "value": "{{accessToken}}", "type": "string"}],
}
token_sql = request(
    "Bearer — MariaDB SELECT",
    "POST",
    "/api/lab/sql",
    {
        "sql": "SELECT category_id,COUNT(*) AS products,AVG(price) AS average_price FROM products GROUP BY category_id HAVING COUNT(*) >= 2"
    },
)
token_sql["request"]["auth"] = token_me["request"]["auth"]
collection["item"] = [token_login, token_me, token_sql] + collection["item"]
collection["item"] += [
    request("Lock viewer (admin cookie)", "PUT", "/api/users/3/lock", {"locked": True}),
    request(
        "Unlock viewer (admin cookie)", "PUT", "/api/users/3/lock", {"locked": False}
    ),
    request("Practice entries", "GET", "/api/practice"),
]
collection["info"][
    "description"
] += " Kế hoạch mới: ngày 4 dùng Token login rồi Bearer requests. Token cần được che trong bằng chứng. MariaDB/DBeaver: xem sổ tay mới. Không dùng repo/dữ liệu nội bộ khi chưa được phép."
(DOCS / "brse-lab.postman_collection.json").write_text(
    json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(
    f'Created {len(cases)} test-case templates, {len(collection["item"])} Postman requests and fixtures.'
)
