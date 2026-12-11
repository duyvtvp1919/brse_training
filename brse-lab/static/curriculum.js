export const TRAINING_PLAN = {
  revision: "brse-plan-v2",
  source: "Ke_hoach_hoc_BrSE_25_ngay_noi_dung_chinh.docx",
  weeks: [
    "Kiến trúc và mô hình hệ thống",
    "Database và thiết kế ERD",
    "Source code, Git và đọc code",
    "Môi trường, dữ liệu và đọc lỗi",
    "Nghiệp vụ và trao đổi kỹ thuật BrSE",
  ],
  days: [
    {
      day: 1,
      title: "Mô hình Client–Server & Request–Response",
      content:
        "Domain, DNS, HTTP/HTTPS; định nghĩa IP/Port; từ URL đến trang hiển thị.",
      exercise:
        "Mở URL demo; xác định hostname, IP, port và scheme. Vẽ trình duyệt → DNS (nếu dùng domain) → kết nối HTTP → response. Giải thích vì sao localhost ở máy khác không trỏ đến server.",
      output: "Sơ đồ truy cập web + giải thích 5 thuật ngữ.",
    },
    {
      day: 2,
      title: "Frontend, Backend, Database",
      content: "Trách nhiệm của FE, BE và DB; xác định trên một tính năng.",
      exercise:
        "Tạo sản phẩm; phân rã static/js/views/products.js (UI), brse_app/validation.py (validation), MariaDB (lưu).",
      output: "Bảng phân rã 3 lớp cho chức năng tạo sản phẩm.",
    },
    {
      day: 3,
      title: "API (1): khái niệm & quan sát",
      content:
        "JSON; GET/POST/PUT/DELETE; status 200/400/401/403/404/500; DevTools Network.",
      exercise:
        "Quan sát GET danh sách, POST tạo, PUT sửa. Ghi method, header, payload, response và Request ID; che cookie/token.",
      output: "Ba request thực tế và giải thích response.",
    },
    {
      day: 4,
      title: "API (2): thực hành Postman",
      content:
        "Header, payload, token; tái hiện 400/401/404; đối chiếu DevTools.",
      exercise:
        "Tải collection; POST /auth/token, dùng Authorization: Bearer. Gọi sản phẩm, thử body giá âm, token sai và ID không tồn tại.",
      output: "Bảng đối chiếu Postman–DevTools cho 3 mã lỗi.",
    },
    {
      day: 5,
      title: "Phân tích logic hệ thống",
      content:
        "Chọn nghiệp vụ; vẽ Sequence User–Web–API–DB; phân tích issue 15 phút.",
      exercise:
        "Vẽ luồng tạo đơn cả nhánh hết hàng. Dùng case đi nhầm cổng 8000 trong Phòng đọc code để phân loại FE/BE/DB và bằng chứng.",
      output: "Sequence Diagram + Issue Report đầu tiên.",
    },
    {
      day: 6,
      title: "Database, MariaDB, Entity & kiểu dữ liệu",
      content:
        "Database/DBMS/DB client; SQL/NoSQL; INT/BIGINT/VARCHAR/TEXT/DECIMAL/DATE/DATETIME/BOOLEAN; NULL/DEFAULT/AUTO_INCREMENT.",
      exercise:
        "Kết nối MariaDB 3307 bằng DBeaver read-only; đọc schema-mariadb.sql; đối chiếu 15 trường và xem DECIMAL giá, DATETIME UTC, AUTO_INCREMENT. DATE được minh họa bằng CAST trong SQL.",
      output: "Data Dictionary tối thiểu 15 trường.",
    },
    {
      day: 7,
      title: "Khóa & quan hệ",
      content: "PK/FK; 1–1, 1–n, n–n; UNIQUE/NOT NULL.",
      exercise:
        "Xác định users–profiles, orders–items và orders–products qua order_items. Thử SKU trùng bằng API; kiểm tra constraint trong DBeaver.",
      output: "Bảng quan hệ và giải thích PK/FK.",
    },
    {
      day: 8,
      title: "Đọc ERD/dữ liệu lịch sử",
      content:
        "Đọc ERD được cấp quyền hoặc mẫu; xem cấu trúc; snapshot và soft delete.",
      exercise:
        "Đặt đơn rồi đổi giá; JOIN để so sánh unit_price với price hiện tại. Xóa mềm sản phẩm, kiểm tra is_deleted và lịch sử.",
      output: "Kết quả đối soát snapshot + soft delete.",
    },
    {
      day: 9,
      title: "Xây dựng ERD 4–6 bảng",
      content: "Entity/Attribute, kiểu MariaDB, PK/FK, bảng trung gian.",
      exercise:
        "Vẽ 5 bảng lõi: users, categories, products, orders, order_items. Các bảng kỹ thuật/OTP nằm ngoài ERD cơ bản.",
      output: "ERD 5 bảng + lý do dùng order_items.",
    },
    {
      day: 10,
      title: "Truy vấn & phân tích dữ liệu",
      content:
        "SELECT/WHERE/ORDER BY/GROUP BY/HAVING/COUNT/SUM/AVG; INNER/LEFT JOIN; DISTINCT/LIKE/IN/BETWEEN; issue dữ liệu 15 phút.",
      exercise:
        "Chạy thư viện SQL trong Phòng thực hành bằng UI và DBeaver. Giải thích kết quả, NULL của LEFT JOIN, bộ lọc và doanh thu approved.",
      output: "Các query và một Issue Report dữ liệu.",
    },
    {
      day: 11,
      title: "Source, IDE & Repository",
      content:
        "VS Code/GitLens; cấu trúc FE/BE; Git, local/remote; init/clone/status; dùng repo được phép.",
      exercise:
        "Đọc README và source. Tạo repo mẫu local hoặc clone repo đã được cấp quyền. Không đưa tài liệu/source nội bộ lên repo cá nhân.",
      output: "Sơ đồ thư mục và git status.",
    },
    {
      day: 12,
      title: "Branching, Commit & Pull/Merge Request",
      content:
        "Branch/commit/add/push/PR; tự review/merge repo thực hành; nhận diện conflict; pull/fetch/rebase ở mức khái niệm.",
      exercise:
        "Thay một ghi chú mẫu trên feature/training-notes; commit và PR ở repo được phép. Chỉ đọc marker conflict; không bắt buộc giải quyết conflict/rebase.",
      output:
        "Commit/PR mẫu và mô tả conflict; không thao tác repo thật khi chưa được phép.",
    },
    {
      day: 13,
      title: "Đọc log & quản lý tài liệu",
      content: "git log/GitLens; ai sửa gì/khi nào; version ERD và Sequence.",
      exercise:
        "Đưa sơ đồ mẫu vào repo thực hành; dùng git log và blame đọc lịch sử thay đổi.",
      output: "Bằng chứng lịch sử của 2 tài liệu.",
    },
    {
      day: 14,
      title: "Đọc code (1): điều kiện & validation",
      content:
        "Biến, if/else, vòng lặp, hàm; chuyển validation thành quy tắc nghiệp vụ.",
      exercise:
        "Mở Phòng đọc code → Validation. Xác định input, biến, điều kiện và thông báo; viết test case giá âm, SKU sai và danh mục không tồn tại.",
      output: "Danh sách quy tắc + test cases từ code.",
    },
    {
      day: 15,
      title: "Đọc code (2): luồng một API",
      content:
        "Request → validation → query → response; đối chiếu Sequence; phân tích issue 15 phút.",
      exercise:
        "Đọc hàm create_order trong brse_app/routes/orders.py. Theo dấu giữ kho, snapshot, transaction, response; so với sơ đồ ngày 5.",
      output: "Ghi chú luồng API và vị trí code nghi ngờ trong issue.",
    },
    {
      day: 16,
      title: "Môi trường & biến môi trường",
      content:
        "Dev/Test/Staging/UAT/Production; .env và thông tin kết nối; có thể dành thời gian còn lại cho issue.",
      exercise:
        "Đọc .env.example: APP_ENV, DB_ENGINE/HOST/PORT/NAME, session; phân biệt DB port 3307 và Web port 8765; che password.",
      output: "Ma trận môi trường và ghi chú cấu hình.",
    },
    {
      day: 17,
      title: "Chạy dự án Dev",
      content:
        "Cài thư viện, khởi động localhost, đọc lỗi startup; hỗ trợ Dev tối đa khoảng 30 phút.",
      exercise:
        "Chạy setup-mariadb.bat lần đầu rồi start.bat; kiểm tra /api/config. Ghi lỗi cài đặt và nhờ Dev nếu quá 30 phút.",
      output: "Startup log, ảnh UI, danh sách bước chạy.",
    },
    {
      day: 18,
      title: "Kết nối MariaDB/DBeaver",
      content:
        "Host, port, DB, username/xác thực; cấu trúc bảng; SELECT/JOIN/LIMIT; ưu tiên read-only.",
      exercise:
        "Dùng data/dbeaver-connection.txt trên máy server; kết nối brse_reader 127.0.0.1:3307/brse_lab; chạy LIMIT và thử xác nhận quyền chỉ đọc.",
      output: "Ảnh cấu hình đã che password và kết quả SELECT.",
    },
    {
      day: 19,
      title: "Kiểm tra chức năng & đối soát DB",
      content:
        "Tạo/sửa/xóa mềm trên UI; kiểm dữ liệu thiếu/trùng/sai; không DML vào DB dự án khi chưa được phép.",
      exercise:
        "Tạo và sửa sản phẩm rồi soft delete qua UI; SELECT bằng DBeaver đối chiếu id, giá, version và is_deleted.",
      output: "Biên bản UI–API–DB cho 3 thao tác.",
    },
    {
      day: 20,
      title: "Đọc lỗi & log",
      content:
        "HTTP status, API response, Console/Network; phân loại FE/BE/DB; issue 15 phút.",
      exercise:
        "Tạo 400/401/403/409 có bằng chứng; đối chiếu Request ID với terminal. Phân biệt lỗi có chủ đích với sự cố thật.",
      output: "Issue Report có expected/actual, môi trường và bằng chứng.",
    },
    {
      day: 21,
      title: "Login/Signup & phân quyền",
      content:
        "Đăng ký/login/reset/OTP; Token/Session/RBAC; sai mật khẩu, OTP hết hạn, tài khoản khóa.",
      exercise:
        "Dùng 3 vai trò; admin khóa viewer, thử login; mở khóa và login lại. Kiểm OTP expiry, reset thu hồi session/token.",
      output: "Luồng auth và ma trận quyền + case tài khoản khóa.",
    },
    {
      day: 22,
      title: "CRUD & thiết kế kiểm thử",
      content:
        "Validation/search/filter/pagination; dữ liệu trùng/thiếu, concurrency, delete; test case và regression.",
      exercise:
        "Tạo Test Case trong Xưởng BrSE: precondition/steps/expected và phạm vi regression; kiểm version/409 ở hai tab.",
      output: "Test Case + regression scope có lý do.",
    },
    {
      day: 23,
      title: "Luồng xử lý File",
      content:
        "Upload/download, S3/Cloudinary ở mức khái niệm; loại/kích thước/lỗi; import/export Excel.",
      exercise:
        "Upload/download PNG, thử sai loại/quá cỡ; import hợp lệ và file có dòng lỗi. Vẽ file local so với object storage; không cần gửi cloud thật.",
      output: "Sơ đồ file + test cases lỗi.",
    },
    {
      day: 24,
      title: "Issue, ảnh hưởng & phối hợp Dev",
      content:
        "CORS/DB/SSL/third party/dependency ở mức khái niệm; Severity vs Priority; impact và root-cause hypothesis.",
      exercise:
        "Tạo Issue Report trong Xưởng BrSE; tách severity/priority, bằng chứng, phạm vi ảnh hưởng, nguyên nhân nghi ngờ và câu hỏi Dev. Gán người phụ trách và bước tiếp theo.",
      output: "Issue Report hoàn chỉnh, trạng thái và việc đang chờ.",
    },
    {
      day: 25,
      title: "Clarification, Handover & đánh giá BrSE",
      content:
        "Tiếp nhận yêu cầu; mục tiêu/phạm vi; hỏi đáp làm rõ; bàn giao quy tắc/ngoại lệ/tiêu chí; theo dõi xử lý và hỏi đáp trực tiếp.",
      exercise:
        "Dùng yêu cầu mẫu “lọc sản phẩm sắp hết hàng”. Lưu Q&A → Handover → Test Case; liên kết bằng mã bài; theo dõi owner/status/waiting/next step, đối chiếu kết quả với yêu cầu.",
      output: "Gói bàn giao Dev/QA + Q&A trực tiếp luồng FE–BE–API–DB.",
    },
  ],
  sql: [
    [
      "SELECT & WHERE",
      "SELECT id, sku, name, price, stock FROM products WHERE is_deleted=0 ORDER BY id DESC LIMIT 10;",
    ],
    [
      "COUNT / SUM / AVG",
      "SELECT COUNT(*) AS product_count, SUM(stock) AS units, AVG(price) AS average_price FROM products WHERE is_deleted=0;",
    ],
    [
      "GROUP BY / HAVING",
      "SELECT category_id, COUNT(*) AS products, AVG(price) AS average_price FROM products WHERE is_deleted=0 GROUP BY category_id HAVING COUNT(*) >= 2;",
    ],
    [
      "INNER JOIN",
      "SELECT p.sku,p.name,c.name AS category,p.price FROM products p INNER JOIN categories c ON c.id=p.category_id WHERE p.is_deleted=0;",
    ],
    [
      "LEFT JOIN",
      "SELECT c.name,COUNT(p.id) AS products FROM categories c LEFT JOIN products p ON p.category_id=c.id AND p.is_deleted=0 GROUP BY c.id,c.name;",
    ],
    [
      "DISTINCT",
      "SELECT DISTINCT category_id FROM products WHERE is_deleted=0;",
    ],
    [
      "LIKE",
      "SELECT sku,name FROM products WHERE name LIKE '%USB%' AND is_deleted=0;",
    ],
    [
      "IN",
      "SELECT sku,name,category_id FROM products WHERE category_id IN (1,3) AND is_deleted=0;",
    ],
    [
      "BETWEEN",
      "SELECT sku,name,price FROM products WHERE price BETWEEN 50000 AND 500000 ORDER BY price;",
    ],
    [
      "ORDER BY / LIMIT / OFFSET",
      "SELECT id,name,price FROM products WHERE is_deleted=0 ORDER BY price DESC,id ASC LIMIT 5 OFFSET 5;",
    ],
    [
      "Snapshot & giá hiện tại",
      "SELECT o.id,i.product_name,i.unit_price AS price_at_order,p.price AS current_price,i.quantity FROM orders o JOIN order_items i ON i.order_id=o.id JOIN products p ON p.id=i.product_id;",
    ],
    [
      "Đối soát tổng tiền",
      "SELECT o.id,o.total,SUM(i.unit_price*i.quantity) AS calculated FROM orders o JOIN order_items i ON i.order_id=o.id GROUP BY o.id,o.total HAVING o.total <> SUM(i.unit_price*i.quantity);",
    ],
    [
      "Doanh thu tháng (MariaDB)",
      "SELECT DATE_FORMAT(created_at,'%Y-%m') AS month,SUM(total) AS revenue FROM orders WHERE status='approved' GROUP BY DATE_FORMAT(created_at,'%Y-%m') ORDER BY month;",
    ],
    [
      "Soft delete",
      "SELECT id,sku,name,is_deleted,version FROM products WHERE is_deleted=1 ORDER BY updated_at DESC;",
    ],
    [
      "NULL và LEFT JOIN",
      "SELECT p.id,p.sku FROM products p LEFT JOIN order_items i ON i.product_id=p.id WHERE i.id IS NULL;",
    ],
    [
      "DATE / DATETIME (MariaDB)",
      "SELECT id,created_at,CAST(created_at AS DATE) AS order_date FROM orders ORDER BY created_at DESC LIMIT 10;",
    ],
  ],
};
