-- Chạy từng câu; tiền dùng VND nguyên, thời gian ISO-8601 UTC.
-- Q1: Sản phẩm đang hoạt động.
SELECT id, sku, name, price, stock FROM products WHERE is_deleted = 0;

-- Q2: Sản phẩm hết hàng.
SELECT sku, name, stock FROM products WHERE stock = 0 AND is_deleted = 0;

-- Q3: Tìm kiếm tên (SQLite LIKE mặc định không casefold toàn bộ Unicode).
SELECT id, name FROM products WHERE name LIKE '%USB%' AND is_deleted = 0;

-- Q4: 5 sản phẩm giá cao nhất, có tie-break bằng id.
SELECT id, name, price FROM products WHERE is_deleted = 0 ORDER BY price DESC, id ASC LIMIT 5;

-- Q5: Trang thứ hai, 5 dòng/trang.
SELECT id, sku, name FROM products WHERE is_deleted = 0 ORDER BY id DESC LIMIT 5 OFFSET 5;

-- Q6: Quan hệ sản phẩm–danh mục.
SELECT p.id, p.name, c.name AS category, p.price FROM products p JOIN categories c ON c.id = p.category_id WHERE p.is_deleted = 0;

-- Q7: Quan hệ đơn–chi tiết, luôn dùng giá snapshot.
SELECT o.id AS order_id, o.status, i.product_name, i.unit_price, i.quantity, i.unit_price * i.quantity AS line_total FROM orders o JOIN order_items i ON i.order_id = o.id ORDER BY o.id DESC;

-- Q8: Tổng tiền UI phải bằng tổng các dòng; kỳ vọng trả về 0 dòng sai lệch.
SELECT o.id, o.total, SUM(i.unit_price * i.quantity) AS calculated FROM orders o JOIN order_items i ON i.order_id = o.id GROUP BY o.id HAVING o.total <> SUM(i.unit_price * i.quantity);

-- Q9: Doanh thu được quy ước là đơn approved; nhóm theo tháng UTC, không phải kế toán thực tế.
SELECT substr(created_at, 1, 7) AS month, SUM(total) AS revenue FROM orders WHERE status = 'approved' GROUP BY substr(created_at, 1, 7) ORDER BY month;

-- Q10: Giá trị tồn kho theo danh mục, kể cả danh mục không có sản phẩm hoạt động.
SELECT c.name, COUNT(p.id) AS product_count, COALESCE(SUM(p.price * p.stock), 0) AS inventory_value FROM categories c LEFT JOIN products p ON p.category_id = c.id AND p.is_deleted = 0 GROUP BY c.id, c.name;
