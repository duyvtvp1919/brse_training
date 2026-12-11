# BrSE Lab — kế hoạch mới 25 ngày

Theo **Ke_hoach_hoc_BrSE_25_ngay_noi_dung_chinh.docx**: MariaDB/DBeaver là môi trường dữ liệu chính; thêm Postman Bearer token, đọc code, phân tích issue, Requirement Clarification và Developer Handover.

Giao diện: **http://localhost:8765**. Máy khác cùng LAN dùng IP server, ví dụ http://192.168.1.31:8765. Không dùng cổng 8000/8001 của ứng dụng khác.

## Chạy trên máy bàn giao

1. Mở Docker Desktop. Container **brse-lab-mariadb** cần đang chạy; nếu đã dừng, dùng `docker compose start mariadb` từ thư mục demo.
2. Chạy `start.bat`, mở URL terminal in ra. Nếu server đã chạy, mở trang trực tiếp, không chạy thêm bản thứ hai trên cùng cổng.
3. Đăng nhập tài khoản mẫu.

| Email | Mật khẩu ban đầu | Quyền |
| --- | --- | --- |
| admin@brse.local | Demo@12345 | Quản trị, khóa/mở khóa, phân quyền, audit, tất cả bài thực hành |
| editor@brse.local | Demo@12345 | CRUD/file/import, duyệt đơn, SQL, bài của mình |
| viewer@brse.local | Demo@12345 | Xem, tạo/xem đơn của mình, viết bài của mình |

Tài khoản đăng ký mới là viewer, cần verify OTP. Hộp thư OTP mô phỏng ở trang đăng nhập. Nếu đã đổi mật khẩu tài khoản mẫu thì dùng mật khẩu mới.

## Cài từ bộ ZIP

Cần **Python 3.10+**, **Docker Desktop** và Chrome/Edge. DBeaver là client ngoài ứng dụng, cài nếu muốn làm bài trực tiếp với DB.

1. Giải nén toàn bộ thư mục.
2. Chạy `setup-mariadb.bat` một lần: tạo venv, cài wheel offline, sinh mật khẩu local, tải/chạy MariaDB, tạo schema và tài khoản read-only. Lần đầu tải Docker image cần mạng.
3. Chạy `start.bat`.

Không cần Node.js hoặc MariaDB cài trực tiếp trên Windows. Thư viện Python đã khóa phiên bản, wheel nằm trong `vendor/`.

**Dự phòng không có Docker:** copy `.env.example` thành `.env`, đặt `DB_ENGINE=sqlite`, chạy `start.bat`. Chức năng nghiệp vụ và Xưởng BrSE vẫn chạy, nhưng bản dự phòng **không đáp ứng bài MariaDB/DBeaver**. Không tự đồng bộ dữ liệu giữa hai backend.

## Kết nối DBeaver

- Driver: **MariaDB**, host: `127.0.0.1`, port: `3307`, database: `brse_lab`.
- Username: `brse_reader`.
- Mật khẩu riêng của máy: mở **data/dbeaver-connection.txt**. Không đưa file này vào Git hoặc ảnh chụp.
- Chỉ có SELECT trên bảng thực hành; `users_public` là view không có password hash. Không có quyền ghi, FILE, đọc session/OTP.

DBeaver dùng địa chỉ trên khi chạy **trên máy server**. MariaDB chỉ bind localhost:3307; giao diện Web truy cập được qua LAN không đồng nghĩa DB mở qua LAN. Không sửa firewall để làm bài này.

## Nội dung demo

- Tuần 1: Client/Server, URL/domain/DNS/IP/port/HTTP/HTTPS; API Inspector; Postman cookie/Bearer; Sequence; case thực tế đi nhầm server ở cổng 8000.
- Tuần 2: MariaDB thật, `schema-mariadb.sql`, ERD 5 bảng lõi, Data Dictionary và 16 query bao phủ đầy đủ các toán tử của kế hoạch.
- Tuần 3: source/Git trên repo được phép; conflict ở mức đọc; Phòng đọc code hiển thị validation, luồng tạo đơn và kiểm quyền từ source hiện hành.
- Tuần 4: .env, startup, DBeaver, đối soát UI–API–DB, đọc status/response/log và Request ID.
- Tuần 5: account lock/OTP/RBAC, CRUD/regression, file/Excel, Xưởng BrSE lưu Issue Report, Q&A, Handover, Test Case; owner/status/waiting/next step và export JSON.

Giữ chức năng cũ: CRUD/search/filter/sort/pagination, soft/restore/hard delete, version/409, đơn nhiều dòng/snapshot/giữ kho/hoàn kho, PNG/JPEG upload/download, import/export XLSX atomic. Email/SMS/push là mô phỏng bổ sung; mobile/cache không còn là ngày học bắt buộc.

## Tài liệu

| Hiện vật | Đường dẫn |
| --- | --- |
| Đối chiếu kế hoạch mới | `static/plan-changes.html`, `docs/doi-chieu-ke-hoach-moi.pdf` |
| Sổ tay mới | `static/handbook.html`, `docs/so-tay-thuc-hanh.pdf` |
| Lộ trình / SQL | `docs/curriculum-v2.json`, `docs/practice-mariadb.sql` |
| ERD cơ bản 5 bảng | `docs/erd-core.mmd` |
| Sequence | `docs/order-sequence.mmd` |
| Postman | `docs/brse-lab.postman_collection.json` hoặc tải trong phòng API theo baseUrl hiện tại |
| Test cases thủ công | `docs/test-cases.xlsx`, `docs/test-cases.csv` — học viên điền Actual/Pass-Fail |
| Mẫu BrSE | `docs/clarification-template.md`, `docs/handover-template.md`, `docs/bug-report-template.md` |
| Báo cáo PDF cũ | `static/review.html`, `docs/ra-soat-tai-lieu.pdf` — bản lưu, không phải kế hoạch hiện hành |

Lộ trình v2 lưu tiến độ bằng khóa trình duyệt riêng, không xóa tiến độ cũ và không tự coi bài mới đã hoàn thành. Hồ sơ Xưởng BrSE lưu theo tài khoản trên database.

## Cấu trúc và cấu hình

| Vị trí | Trách nhiệm |
| --- | --- |
| `server.py` | Khởi động server; lệnh chạy vẫn là `python server.py` |
| `brse_app/config.py` | Đọc `.env` và cấu hình dùng chung |
| `brse_app/http.py` | HTTP, session, Host/Origin, transaction và xử lý lỗi |
| `brse_app/routes/` | API theo chức năng: auth, products, orders, files, spreadsheets, users, lab, practice |
| `brse_app/validation.py`, `security.py` | Kiểm tra dữ liệu, mật khẩu và token |
| `brse_app/services.py`, `database.py` | Khởi tạo DB, audit/thông báo và adapter MariaDB |
| `static/js/main.js`, `router.js` | Khởi động giao diện và chuyển trang |
| `static/js/core/` | State, gọi API/Inspector và tiện ích giao diện |
| `static/js/views/`, `static/js/events/` | Render từng màn hình và xử lý thao tác người dùng |
| `tools/build_curriculum.py` → `static/curriculum.js` | Nguồn nội dung 25 ngày và file sinh tự động |
| `schema-mariadb.sql`, `schema.sql`, `compose.yaml` | Schema MariaDB/SQLite và container DB riêng ở localhost:3307 |

Frontend dùng ES modules của trình duyệt, không cần bundler hay Node để chạy demo. Mở qua server HTTP. Phòng đọc code lấy hàm Python thực tế và số dòng bằng `inspect`, không phụ thuộc vị trí dòng cố định.

Khi sửa một chức năng, tìm API trong `brse_app/routes/` và màn hình tương ứng trong `static/js/views/`. Quyền truy cập chung và commit/rollback nằm ở `http.py`; các endpoint giữ kiểm tra quyền nghiệp vụ riêng. Không commit trong endpoint trừ trường hợp cần thiết đã có: lưu số lần OTP sai và xóa bản ghi file trước khi xóa file trên đĩa.

## Git và định dạng code

`.gitignore` bỏ qua `.env`, môi trường Python, cache, database/uploads/backups trong `data/`, kết quả test, log, công cụ tạm và bản ZIP bàn giao. File cấu hình mẫu, schema, samples và wheel cài offline vẫn được giữ trong Git. PDF/ảnh preview và Excel test cases có thể sinh lại từ source; CSV test cases vẫn được giữ.

Công cụ dưới đây chỉ dành cho bảo trì, không bắt buộc để chạy demo:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m black .
.\.venv\Scripts\python.exe -m ruff check .
npm ci
npm run format
```

Kiểm tra định dạng mà không sửa file: `python -m black --check .` và `npm run format:check`. Sửa nội dung học trong `tools/build_curriculum.py`, sau đó chạy `python tools/build_curriculum.py` và `python tools/build_guide_v2.py`. Chạy `python tools/build_materials.py` để sinh lại Excel test cases và tài liệu/mẫu liên quan.

## Biến môi trường

`.env` bị Git ignore; không đưa secret vào source. Biến đã đặt trong terminal ưu tiên hơn `.env`.

- `APP_ENV`: dev/test/staging/uat — nhãn cấu hình, không phải pipeline tự động.
- `DB_ENGINE`: mariadb hoặc sqlite.
- `DB_HOST/PORT/NAME/USER/PASSWORD`: kết nối ứng dụng; không cấp account ghi này cho bài DBeaver chỉ đọc.
- `DB_READONLY_USER/PASSWORD`: account đọc riêng.
- `DB_PATH`: SQLite dự phòng và đường dẫn liên quan uploads; giữ nguyên khi chuyển sang MariaDB để không mất liên kết file.
- `PORT=8765`: Web/API, khác `DB_PORT=3307`.
- `BIND_HOST/ALLOWED_HOSTS`: địa chỉ lắng nghe và danh sách Host cho phép.

Máy bàn giao giữ Web LAN `0.0.0.0:8765` và các IP đã cho phép. **Quy tắc firewall BrSE-Lab-LAN-8765 đã được gỡ theo yêu cầu trước đó; bản cập nhật này không tạo lại hay thay đổi firewall.** `localhost` trên máy khác chỉ máy đó; máy khác phải dùng IP của server.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_api.py -v
.\.venv\Scripts\python.exe tests/test_mariadb.py
```

Suite đầu dùng SQLite riêng trong test-results. Suite sau tạo schema MariaDB `brse_test_*` và gỡ đúng schema đó sau khi chạy, không chạy trên `brse_lab`. Browser test cần Playwright/Chrome; không cần cài Playwright để dùng demo. Kết quả tại `docs/verification.txt`.

## Dữ liệu và sao lưu

MariaDB lưu trong Docker volume `brse-training_brse-mariadb-data`. `tools/bootstrap_mariadb.py` chỉ import SQLite vào schema chưa có users, giữ ID; không đè DB MariaDB đã có. Báo cáo: `data/migration-report.json`, backup SQLite: `data/backups/`. File SQLite gốc và uploads được giữ lại.

Dừng DB bằng `docker compose stop`, mở lại bằng `docker compose start`. Không dùng `down -v` để khởi động lại vì sẽ xóa volume dữ liệu.

Chọn backend sau khi chuẩn bị: `python tools/select_database.py mariadb` hoặc `sqlite`, rồi restart. Đây là chọn nguồn dữ liệu, không đồng bộ hai chiều; thay đổi trên backend này không tự xuất hiện ở backend kia.

## Giới hạn

Chỉ dùng dữ liệu giả trên local/LAN thực hành tin cậy. Hộp thư OTP có thể đọc theo email; không công khai ra Internet. Auth/RBAC được kiểm tra thật nhưng không thay thế security audit/vận hành production.

DNS/HTTPS/NoSQL/cloud storage/SSL/dependency/third-party là kiến thức khái niệm hoặc case như kế hoạch, không dựng hay làm hỏng dịch vụ thật. Git/PR/DBeaver sử dụng công cụ thật ngoài ứng dụng, chỉ thao tác repo/DB được cấp quyền. Không bắt buộc giải quyết conflict hoặc rebase thật.

SQL UI dùng account read-only, giới hạn thời gian và 200 dòng trả về. MariaDB dùng named lock để giữ ghi tuần tự cho demo nhỏ, không phải thiết kế tối ưu tải lớn. Upload dùng JSON Base64 và kiểm tra loại/dung lượng/chữ ký, không antivirus. Email/SMS/push không gửi thật.
