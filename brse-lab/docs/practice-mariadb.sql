-- SELECT & WHERE
SELECT id, sku, name, price, stock FROM products WHERE is_deleted=0 ORDER BY id DESC LIMIT 10;

-- COUNT / SUM / AVG
SELECT COUNT(*) AS product_count, SUM(stock) AS units, AVG(price) AS average_price FROM products WHERE is_deleted=0;

-- GROUP BY / HAVING
SELECT category_id, COUNT(*) AS products, AVG(price) AS average_price FROM products WHERE is_deleted=0 GROUP BY category_id HAVING COUNT(*) >= 2;

-- INNER JOIN
SELECT p.sku,p.name,c.name AS category,p.price FROM products p INNER JOIN categories c ON c.id=p.category_id WHERE p.is_deleted=0;

-- LEFT JOIN
SELECT c.name,COUNT(p.id) AS products FROM categories c LEFT JOIN products p ON p.category_id=c.id AND p.is_deleted=0 GROUP BY c.id,c.name;

-- DISTINCT
SELECT DISTINCT category_id FROM products WHERE is_deleted=0;

-- LIKE
SELECT sku,name FROM products WHERE name LIKE '%USB%' AND is_deleted=0;

-- IN
SELECT sku,name,category_id FROM products WHERE category_id IN (1,3) AND is_deleted=0;

-- BETWEEN
SELECT sku,name,price FROM products WHERE price BETWEEN 50000 AND 500000 ORDER BY price;

-- ORDER BY / LIMIT / OFFSET
SELECT id,name,price FROM products WHERE is_deleted=0 ORDER BY price DESC,id ASC LIMIT 5 OFFSET 5;

-- Snapshot & giá hiện tại
SELECT o.id,i.product_name,i.unit_price AS price_at_order,p.price AS current_price,i.quantity FROM orders o JOIN order_items i ON i.order_id=o.id JOIN products p ON p.id=i.product_id;

-- Đối soát tổng tiền
SELECT o.id,o.total,SUM(i.unit_price*i.quantity) AS calculated FROM orders o JOIN order_items i ON i.order_id=o.id GROUP BY o.id,o.total HAVING o.total <> SUM(i.unit_price*i.quantity);

-- Doanh thu tháng (MariaDB)
SELECT DATE_FORMAT(created_at,'%Y-%m') AS month,SUM(total) AS revenue FROM orders WHERE status='approved' GROUP BY DATE_FORMAT(created_at,'%Y-%m') ORDER BY month;

-- Soft delete
SELECT id,sku,name,is_deleted,version FROM products WHERE is_deleted=1 ORDER BY updated_at DESC;

-- NULL và LEFT JOIN
SELECT p.id,p.sku FROM products p LEFT JOIN order_items i ON i.product_id=p.id WHERE i.id IS NULL;

-- DATE / DATETIME (MariaDB)
SELECT id,created_at,CAST(created_at AS DATE) AS order_date FROM orders ORDER BY created_at DESC LIMIT 10;
