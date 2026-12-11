import json
from html import escape as e
from pathlib import Path

root = Path(__file__).resolve().parents[1]
plan = json.loads((root / "docs/curriculum-v2.json").read_text(encoding="utf-8"))


def page(title, body):
    return (
        '<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'
        + e(title)
        + '</title><link rel="stylesheet" href="style.css"></head><body><article class="document">'
        + body
        + "</article></body></html>"
    )


changes = """<header><span class="eyebrow">KẾ HOẠCH HIỆN HÀNH · BẢN V2</span><h1>Đối chiếu kế hoạch BrSE mới</h1><p>Nguồn: <strong>Ke_hoach_hoc_BrSE_25_ngay_noi_dung_chinh.docx</strong>. Nội dung được đọc đầy đủ và dùng để cập nhật demo; file DOCX gốc không bị sửa.</p><p><a href="/">Về demo</a> · <a href="handbook.html">Sổ tay hiện hành</a></p></header>
<div class="notice success">Demo chuyển trọng tâm sang MariaDB/DBeaver, đọc code và giao tiếp kỹ thuật BrSE. Nội dung kế hoạch đã có trong tài liệu được phân biệt với quy tắc nghiệp vụ/bài thực hành do demo bổ sung.</div>
<table><thead><tr><th>Nhóm ngày</th><th>Thay đổi theo kế hoạch mới</th><th>Demo đã cập nhật</th></tr></thead><tbody>
<tr><td>1</td><td>Thêm domain/DNS/HTTP/HTTPS, IP/port mức khái niệm</td><td>Bài phân tích URL và truy cập web trong lộ trình/sổ tay; case localhost vs IP LAN.</td></tr>
<tr><td>3–4</td><td>Tách quan sát API và thực hành Postman/token</td><td>Cookie cho Web, endpoint Bearer token cho Postman; tải collection theo baseUrl hiện tại.</td></tr>
<tr><td>6–10</td><td>MariaDB là DBMS chính, DBeaver là client</td><td>MariaDB container riêng, driver Python, schema InnoDB, tài khoản read-only. SQLite chỉ là fallback có ghi rõ.</td></tr>
<tr><td>9</td><td>ERD khoảng 4–6 bảng</td><td>ERD 5 bảng lõi; các bảng auth/file/training thuộc phần mở rộng.</td></tr>
<tr><td>10,18–19</td><td>SQL nâng cao và đối soát MariaDB</td><td>16 query: GROUP BY/HAVING/AVG/DISTINCT/IN/BETWEEN/INNER/LEFT JOIN/LIMIT; kết nối DBeaver thật.</td></tr>
<tr><td>11–13</td><td>Gộp Git cơ bản; conflict chỉ đọc; repo được phép</td><td>Hướng dẫn không bắt buộc rebase/giải quyết conflict; không push tài liệu nội bộ lên repo cá nhân.</td></tr>
<tr><td>14–15</td><td>Thêm đọc code validation và luồng API</td><td>Phòng đọc code hiển thị đoạn nguồn thật có số dòng; câu hỏi chuyển code thành quy tắc/test case.</td></tr>
<tr><td>5,10,15,20</td><td>Issue thực tế khoảng 15 phút</td><td>Case lịch sử gọi nhầm cổng đã xác nhận và nơi ghi issue từ bằng chứng API/UI/DB; không giả lập sự cố rồi gọi là lỗi thực tế.</td></tr>
<tr><td>21</td><td>Thêm ngoại lệ tài khoản bị khóa</td><td>Admin khóa/mở khóa, thu hồi session/token; login tài khoản khóa trả 403.</td></tr>
<tr><td>22</td><td>Test Case và Regression Testing</td><td>Mẫu/bộ test có preconditions, steps, expected, actual, regression scope và lý do.</td></tr>
<tr><td>23</td><td>Tập trung File/Excel; cloud mức khái niệm</td><td>Giữ upload/download/Excel thật; cloud giải thích trong sổ tay. Email/SMS/push là bổ sung mô phỏng.</td></tr>
<tr><td>24–25</td><td>Severity/Priority/Impact, Clarification, Handover, owner/status/next step</td><td>Xưởng BrSE lưu 4 loại hồ sơ vào DB, phân quyền theo tài khoản, version/409, lọc, sửa/xóa và xuất JSON.</td></tr>
</tbody></table>
<h2>Những phần cần dùng công cụ ngoài demo</h2><p>Git/PR, DBeaver, Draw.io/Mermaid dùng công cụ thật. Repo/project DB chỉ được thao tác theo quyền đã cấp. Domain/DNS/HTTPS, SQL/NoSQL, S3/Cloudinary, SSL và dependency conflicts là bài khái niệm/case; không triển khai hay làm hỏng dịch vụ ngoài. Mobile/cache không còn là ngày học bắt buộc.</p>
<h2>Dữ liệu và quyền truy cập</h2><p>Database MariaDB mới tách biệt dịch vụ Docker hiện có, chỉ mở DB trên localhost:3307. Dữ liệu SQLite được copy giữ ID; bản gốc/backup/uploads được giữ. Web vẫn cổng 8765 và cấu hình LAN cũ. Không mở lại hoặc sửa firewall theo yêu cầu đã có trước đó.</p>
<h2>Giới hạn xác nhận</h2><p>Các bài cần mentor hỏi đáp, xác nhận nghiệp vụ hoặc review repo được ghi là hoạt động của người học/người hướng dẫn. Checkbox hoàn thành hay trạng thái issue không tự chứng minh năng lực hoặc xác nhận yêu cầu đã được Dev thực hiện. Tài liệu PDF cũ được giữ để tham khảo lịch sử, không dùng làm kế hoạch hiện hành.</p>"""
(root / "static/plan-changes.html").write_text(
    page("Đối chiếu kế hoạch BrSE mới", changes), encoding="utf-8"
)
body = """<header><span class="eyebrow">BRSE LAB · KẾ HOẠCH MỚI 25 NGÀY</span><h1>Sổ tay thực hành MariaDB & BrSE</h1><p>Theo <strong>Ke_hoach_hoc_BrSE_25_ngay_noi_dung_chinh.docx</strong>. 5 tuần, 25 ngày, 1,5–2 giờ/ngày. Các quy tắc nghiệp vụ cụ thể là lựa chọn của demo để tạo bài thực hành, không phải thông tin đã được nêu chi tiết trong kế hoạch.</p><p><a href="/">Về demo</a> · <a href="plan-changes.html">Đối chiếu kế hoạch</a></p></header>
<h2>Khởi động và kiểm tra đúng server</h2><ol><li>Lần đầu: mở Docker Desktop, chạy setup-mariadb.bat. Lần sau: giữ MariaDB container đang chạy, chạy start.bat.</li><li>Mở http://localhost:8765 trên máy server. Máy khác dùng IP LAN của server, hiện tại http://192.168.1.31:8765; localhost trên máy khác là chính máy đó.</li><li>GET /api/config phải trả application=brse-lab và db_engine=mariadb. Nếu trả HTML/WSGIServer thì có thể đang đi nhầm ứng dụng.</li><li>Đăng nhập admin@brse.local / Demo@12345; editor/viewer cùng mật khẩu ban đầu. Không dùng dữ liệu thật.</li></ol>
<p>Cổng Web/API 8765 khác cổng MariaDB 3307. Container DB riêng, chỉ map 127.0.0.1:3307. Quy tắc firewall demo đã được gỡ theo yêu cầu; bản cập nhật không tự thêm lại. SQLite vẫn có thể dùng dự phòng nhưng không đáp ứng bài MariaDB của khóa này.</p>
<h2>Ngày 1: từ URL đến trang web</h2><pre>http://localhost:8765/             http://192.168.1.31:8765/
scheme | hostname | port | path    scheme | IP LAN | port | path

Gõ URL → phân giải tên (domain/localhost nếu cần) → kết nối tới IP:port
→ gửi HTTP request → server xử lý → trả status/header/body → browser dựng UI.
HTTPS thêm TLS để bảo vệ kết nối; demo hiện dùng HTTP trong mạng thực hành.
Nếu URL đã là IP thì không cần truy vấn DNS để tìm IP của hostname đó.</pre>
<p>Domain là tên; DNS ánh xạ tên tới địa chỉ; IP xác định địa chỉ mạng; port chọn dịch vụ. Không tự giả định đổi localhost thành 0.0.0.0 trong URL sẽ giúp máy khác truy cập: 0.0.0.0 là địa chỉ bind của server.</p>
<h2>API và Postman — ngày 3–4</h2><ol><li>Mở F12/Network và quan sát GET danh sách, POST tạo, PUT sửa, DELETE xóa mềm; ghi method, URL, header, payload, response và Request ID.</li><li>Tải collection trong phòng API; baseUrl được đặt theo URL hiện tại. Hoặc import docs/brse-lab.postman_collection.json và sửa baseUrl.</li><li>Chạy “Token login — ngay 4”: POST /api/auth/token với email/password. Script Postman lưu access_token vào biến accessToken.</li><li>Chạy “Bearer — current user” và “Bearer — MariaDB SELECT” với Authorization: Bearer {{accessToken}}.</li><li>Token sai/thiếu/hết hạn →401; dữ liệu giá âm →400; ID không tồn tại →404. Đối chiếu response thật với DevTools.</li></ol><p>Web dùng session cookie HttpOnly; Postman có thể dùng Bearer header. Cả hai cùng được thu hồi khi reset mật khẩu hoặc khóa tài khoản. Không chụp/chia sẻ token, cookie hay mật khẩu trong issue report. Nút HTTP lỗi trong phòng API là response được tạo có chủ đích, không tự được coi là sự cố.</p>
<h2 id="database">MariaDB và DBeaver</h2><table><tr><th>Thành phần</th><th>Vai trò / thông số</th></tr><tr><td>Database</td><td>brse_lab — tập dữ liệu/schema của demo</td></tr><tr><td>DBMS</td><td>MariaDB 11.4, container brse-lab-mariadb, InnoDB</td></tr><tr><td>Database client</td><td>DBeaver dùng để kết nối/xem cấu trúc/chạy SQL</td></tr><tr><td>Kết nối trên máy server</td><td>Driver MariaDB, Host 127.0.0.1, Port 3307, Database brse_lab, User brse_reader</td></tr><tr><td>Password</td><td>Mở data/dbeaver-connection.txt trên máy server; giữ file này ngoài Git và ảnh chụp</td></tr><tr><td>Quyền</td><td>SELECT trên bảng thực hành, không DML/DDL/FILE. users_public là view không có password hash.</td></tr></table>
<p>Trong DBeaver: New Database Connection → MariaDB → nhập thông tin → Test Connection → mở Tables/Columns/Constraints/Foreign Keys. Có thể cần mạng để DBeaver tải JDBC driver lần đầu. Kết nối trên localhost dùng trong lab này; phương thức xác thực của dự án thật phải theo thông tin được cấp. Không INSERT/UPDATE/DELETE trực tiếp trên DB dự án khi chưa được phân quyền/phê duyệt.</p>
<h3>ERD cơ bản 5 bảng</h3><pre>users 1 ── n orders 1 ── n order_items n ── 1 products
categories 1 ── n products

orders ↔ products là n–n qua order_items.
UNIQUE(order_id, product_id): không lặp sản phẩm trong cùng đơn.
Nguồn chỉnh sửa được: docs/erd-core.mmd.
Mở rộng 1–1: users ↔ profiles (user_id vừa PK vừa FK).
Các bảng sessions/otps/files/practice_entries nằm ngoài ERD cơ bản.</pre>
<h3>Kiểu dữ liệu và ràng buộc</h3><table><tr><th>Ví dụ field</th><th>Kiểu MariaDB / quy tắc</th></tr><tr><td>users.id, products.id, orders.id</td><td>BIGINT PRIMARY KEY AUTO_INCREMENT</td></tr><tr><td>users.email, products.sku</td><td>VARCHAR + NOT NULL + UNIQUE</td></tr><tr><td>products.name, categories.name</td><td>VARCHAR; độ dài hợp lệ được kiểm tra ở API</td></tr><tr><td>products.category_id, orders.user_id, order_items.order_id/product_id</td><td>BIGINT FOREIGN KEY; không tham chiếu bản ghi không tồn tại</td></tr><tr><td>products.stock, order_items.quantity, products.version</td><td>INT; stock ≥0, quantity &gt;0; version tăng khi sửa</td></tr><tr><td>products.price, order_items.unit_price</td><td>DECIMAL(15,0), tiền VND nguyên</td></tr><tr><td>orders.total</td><td>DECIMAL(18,0); tổng snapshot theo dòng</td></tr><tr><td>products.is_deleted, users.verified/is_locked</td><td>BOOLEAN (MariaDB biểu diễn qua TINYINT); DEFAULT FALSE</td></tr><tr><td>created_at/updated_at</td><td>DATETIME UTC; API trả ISO-8601 có múi giờ UTC</td></tr><tr><td>orders.shipping_address, order_items.product_name</td><td>Snapshot địa chỉ/tên tại thời điểm đặt</td></tr><tr><td>notifications.body, audit_logs.detail</td><td>TEXT; một số cột user_id được phép NULL</td></tr><tr><td>DATE</td><td>Thực hành CAST(created_at AS DATE); demo không thêm cột ngày không có ý nghĩa nghiệp vụ chỉ để minh họa.</td></tr></table>
<h2>Thư viện SQL — ngày 10 và 18</h2><p>Chạy từng câu ở phòng API/SQL hoặc DBeaver. Giải thích tập dữ liệu trả về, không chỉ chụp câu SQL. Tiền nguyên VND; doanh thu bài tập chỉ tính đơn approved, nhóm tháng UTC.</p>"""
for title, sql in plan["sql"]:
    body += "<h3>" + e(title) + "</h3><pre>" + e(sql) + "</pre>"
body += """<h2>Đọc code — ngày 14–15</h2><p>Phòng đọc code lấy trực tiếp đoạn nguồn server.py, có số dòng. Validation: đọc biến, hàm, if/điều kiện, vòng lặp; chuyển thành quy tắc và giá trị test biên. Luồng tạo đơn: request → user/role → validate → kiểm kho → INSERT order/items → trừ kho → notification/audit → commit/response. Nếu một dòng lỗi, transaction rollback toàn bộ.</p><p>So sánh với docs/order-sequence.mmd và sơ đồ ngày 5. Phân biệt quy tắc nghiệp vụ (không đặt quá tồn) với chi tiết kỹ thuật (named lock để tuần tự hóa ghi trong demo). Không chỉnh code dự án thật chỉ để hoàn thành bài đọc.</p>
<h2>Git — ngày 11–13</h2><p>Chỉ dùng repo thực hành hoặc repo đã được cấp quyền. Không đưa source/tài liệu/dữ liệu nội bộ lên repo cá nhân. Chưa có quyền/xác nhận thì không push/merge vào repo dự án thật. Các lệnh sau chỉ dành cho bản sao demo được phép:</p><pre>git init
git status
git add README.md .gitignore
git commit -m "docs: add training overview"
git branch -M main
git switch -c feature/training-notes
# Viết một ghi chú mẫu, không chứa dữ liệu nội bộ.
git add docs/learning-notes.md
git commit -m "docs: describe API flow"
git log --oneline --graph --all
git blame docs/learning-notes.md
# Chỉ khi repo/remote được cấp phép:
git remote add origin &lt;AUTHORIZED_REPOSITORY_URL&gt;
git push -u origin feature/training-notes</pre><p>Tạo PR/MR, tự review/merge trong repo thực hành. Chỉ nhận diện conflict qua marker &lt;&lt;&lt;&lt;&lt;&lt;&lt;, =======, &gt;&gt;&gt;&gt;&gt;&gt;&gt; không yêu cầu resolve/rebase thật. Pull/fetch/rebase học ở mức khái niệm. Không tự chạy lệnh sửa lịch sử trên repo chung.</p>
<h2>Auth, CRUD và File — ngày 21–23</h2><ul><li>OTP 6 số, mặc định 300 giây, tối đa 5 lần sai, dùng một lần; resend vô hiệu mã cũ. Reset thu hồi mọi phiên/token.</li><li>Admin khóa account sẽ thu hồi phiên; đúng mật khẩu nhưng bị khóa →403; mở khóa phải login lại. Không tự khóa chính mình.</li><li>SKU unique kể cả thùng rác; giá/tồn không âm. UI chỉ giúp nhập liệu, backend là nơi kiểm tra.</li><li>Sửa đồng thời dùng version; bản cũ →409, không ghi đè. Soft delete/restore giữ lịch sử. Hard delete chỉ admin và không còn ảnh/đơn tham chiếu.</li><li>Đơn hàng giữ snapshot giá/tên/địa chỉ và giữ kho trong transaction. Từ chối pending hoàn kho một lần; approved/rejected không đổi tiếp trong demo.</li><li>PNG/JPEG ≤2MB; chữ ký phù hợp phần mở rộng. File local, metadata trong DB. S3/Cloudinary chỉ là kiến thức kiến trúc, không gửi cloud thật.</li><li>XLSX ≤2MB/500 dòng, header sku,name,category_id,price,stock. Một dòng lỗi → hủy cả file/422; không nhận công thức; import chỉ tạo mới.</li></ul>
<h2>Xưởng BrSE — ngày 22,24,25</h2><p>Bốn loại hồ sơ được lưu trong database theo tài khoản: Issue Report, Requirement Clarification, Developer Handover, Test Case & Regression. Có lọc, chỉnh sửa, xóa, version/409, export JSON. Admin xem tất cả; học viên chỉ truy cập bài của mình.</p><table><tr><th>Hồ sơ</th><th>Nội dung cần làm rõ</th></tr><tr><td>Issue Report</td><td>Hiện tượng/steps/expected/actual/environment/evidence, Severity, Priority, Impact Scope, giả thuyết nguyên nhân, thông tin cần Dev xác nhận.</td></tr><tr><td>Clarification</td><td>Yêu cầu ban đầu, mục tiêu/phạm vi, giả định, câu hỏi, trả lời/người xác nhận, quyết định.</td></tr><tr><td>Handover</td><td>Yêu cầu đã làm rõ, quy tắc, ngoại lệ, acceptance criteria, nguồn Q&A, ảnh hưởng UI/API/DB và regression.</td></tr><tr><td>Test Case</td><td>Preconditions/test data, steps, Expected Result, Actual/Pass-Fail, phạm vi regression và lý do.</td></tr><tr><td>Theo dõi</td><td>Owner, status, vấn đề đang chờ, next step; không coi resolved là tự động nghiệm thu.</td></tr></table>
<p><strong>Severity</strong> mô tả mức nghiêm trọng của ảnh hưởng; <strong>Priority</strong> mô tả thứ tự cần xử lý theo bối cảnh. Root cause hypothesis phải tách khỏi nguyên nhân đã xác nhận. Regression scope cần nêu chức năng có thể bị ảnh hưởng bởi cách sửa, không mặc định “test lại tất cả” hoặc chỉ retest đúng một case.</p>
<h3>Bài tổng hợp ngày 25</h3><p>Yêu cầu giả định: “Tôi muốn xem sản phẩm sắp hết hàng.” Đây là bài làm rõ, không phải chức năng đã có trong demo. Hỏi ngưỡng, gồm tồn 0 không, xử lý soft delete, quyền xem, phạm vi tìm/lọc/phân trang. Lưu Q&A, chuyển thành Handover, liên kết Test Case bằng mã bài, gán owner/status/next step và trình bày luồng FE–BE–API–DB.</p>
<h2>Issue 15 phút và đọc lỗi</h2><p>Case lịch sử thật: request SQL ở cổng 8000 nhận trang CSRF 403 vì đi tới ứng dụng Docker khác. Bằng chứng: /api/config trả HTML/WSGIServer thay vì JSON brse-lab. Cách xử lý đã làm: dùng đúng cổng 8765 và chặn bind trùng cổng. Bài học: kiểm URL/port/server identity trước khi sửa cơ chế xác thực.</p><p>CORS là chính sách trình duyệt, không phải mọi failed fetch đều là CORS. Lỗi DB cần kiểm host/port/credential/service/log; SSL kiểm thời hạn/hostname/chuỗi chứng chỉ; third-party kiểm status/timeout; dependency kiểm môi trường và version. Các tình huống khái niệm không yêu cầu cố tình làm hỏng DB/SSL/dịch vụ thật. Bài setup vượt 30 phút nên nhờ Dev hỗ trợ theo kế hoạch.</p>
<h2>Lộ trình 25 ngày và đầu ra gợi ý</h2><p>Nội dung học được tóm tắt từ DOCX; bài tập/đầu ra dưới đây được demo bổ sung để thực hành và review. Tiến độ v2 không tự kế thừa checkbox bản cũ.</p>"""
for i, week in enumerate(plan["weeks"]):
    body += "<h2>Tuần " + str(i + 1) + " · " + e(week) + "</h2>"
    for day in plan["days"][i * 5 : i * 5 + 5]:
        body += (
            "<h3>Ngày "
            + str(day["day"])
            + " · "
            + e(day["title"])
            + "</h3><p><strong>Nội dung:</strong> "
            + e(day["content"])
            + "</p><p><strong>Thực hành:</strong> "
            + e(day["exercise"])
            + "</p><p><strong>Đầu ra gợi ý:</strong> "
            + e(day["output"])
            + "</p>"
        )
body += """<h2>Hiện vật và nguồn đối chiếu</h2><p>docs/erd-core.mmd, docs/order-sequence.mmd, docs/practice-mariadb.sql, docs/test-cases.xlsx, docs/clarification-template.md, docs/handover-template.md, docs/bug-report-template.md. Actual/Pass-Fail của test cases để người học điền, không phải kết quả tự động đã đạt.</p><ul><li><a href="https://mariadb.com/docs/server/server-management/automated-mariadb-deployment-and-administration/docker-and-mariadb/mariadb-server-docker-official-image-environment-variables">MariaDB — Docker image environment variables</a>: cấu hình và hành vi khi volume đã có dữ liệu.</li><li><a href="https://mariadb.com/docs/server/reference/sql-statements/account-management-sql-statements/grant">MariaDB — GRANT</a>: cấp quyền SELECT theo bảng/account.</li><li><a href="https://mariadb.com/docs/server/ha-and-performance/optimization-and-tuning/query-optimizations/query-limits-and-timeouts">MariaDB — Query limits and timeouts</a>: giới hạn thời gian truy vấn.</li></ul><p>Git/PR/DBeaver/Draw.io và hỏi đáp trực tiếp vẫn do người học/người hướng dẫn thực hiện ngoài ứng dụng. Demo không tự tạo PR hay gửi thông tin cho Dev/khách hàng.</p>"""
(root / "static/handbook.html").write_text(
    page("Sổ tay kế hoạch BrSE mới", body), encoding="utf-8"
)
print("Generated handbook and change mapping for the new DOCX plan.")
