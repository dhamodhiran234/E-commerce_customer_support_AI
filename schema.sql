DROP DATABASE IF EXISTS shopdb;
CREATE DATABASE shopdb CHARACTER SET utf8mb4;
USE shopdb;
CREATE TABLE products(id INT PRIMARY KEY, name VARCHAR(80), description VARCHAR(255), category VARCHAR(40), price DECIMAL(10,2), stock INT);
CREATE TABLE orders(order_id VARCHAR(10) PRIMARY KEY, customer VARCHAR(60), status VARCHAR(30), order_date DATE, expected_delivery DATE NULL, delivered_on DATE NULL);
CREATE TABLE order_items(order_id VARCHAR(10), product_id INT, qty INT, PRIMARY KEY(order_id,product_id),
 FOREIGN KEY(order_id) REFERENCES orders(order_id), FOREIGN KEY(product_id) REFERENCES products(id));
CREATE TABLE info(id INT AUTO_INCREMENT PRIMARY KEY, type ENUM('shipping','returns','faq'), title VARCHAR(120), content TEXT);
CREATE TABLE tickets(id INT AUTO_INCREMENT PRIMARY KEY, order_id VARCHAR(10), issue TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

INSERT INTO products VALUES
(1,'AeroBeat Wireless Headphones','Over-ear Bluetooth, 40h battery, built-in mic','Headphones',1799,25),
(2,'BassPro Wireless Headphones','Over-ear wireless, deep bass, 30h battery','Headphones',1499,12),
(3,'QuietMax ANC Headphones','Wireless, active noise cancellation, 35h battery','Headphones',3999,8),
(4,'PocketPods Wireless Earbuds','True wireless earbuds, 24h with case, IPX4','Earbuds',1299,40),
(5,'StudioWire Headphones','Wired over-ear headphones for clear sound','Headphones',899,0),
(6,'PulseFit Smartwatch','Heart rate, SpO2, 7 day battery','Wearables',2499,15),
(7,'VoltGo 10000mAh Power Bank','Fast charging, two USB ports','Accessories',999,60),
(8,'KeyLite Wireless Keyboard','Compact Bluetooth keyboard','Computer',1599,18),
(9,'GlideX Wireless Mouse','Silent clicks, 12 month battery','Computer',599,50),
(10,'BoomBox Mini Speaker','Portable Bluetooth speaker, IPX7, 12h','Speakers',1899,0),
(11,'LumaDesk LED Lamp','Dimmable desk lamp with USB port','Home',1199,22);

INSERT INTO orders VALUES
('ORD1001','Asha Demo','Delivered','2026-12-01','2026-12-06','2026-12-05'),
('ORD1002','Ravi Sample','Delivered','2026-12-12','2026-12-18','2026-12-18'),
('ORD1003','Meena Test','Out for delivery','2026-12-19','2026-12-23',NULL),
('ORD1004','John Mock','Shipped','2026-12-20','2026-12-26',NULL),
('ORD1005','Priya Example','Shipped','2026-12-21','2026-12-27',NULL),
('ORD1006','Karan Demo','Processing','2026-12-22','2026-12-29',NULL),
('ORD1007','Sara Sample','Cancelled','2026-12-10',NULL,NULL),
('ORD1008','Vikram Test','Delayed','2026-12-14','2026-12-28',NULL),
('ORD1009','Nila Mock','Returned','2026-11-25','2026-11-30','2026-11-29'),
('ORD1010','Arjun Example','Processing','2026-12-23','2026-12-30',NULL);

INSERT INTO order_items VALUES
('ORD1001',1,1),('ORD1002',4,1),('ORD1003',9,2),('ORD1004',6,1),('ORD1005',2,1),('ORD1005',7,1),
('ORD1006',8,1),('ORD1007',10,1),('ORD1008',3,1),('ORD1009',11,1),('ORD1010',4,2);

INSERT INTO info(type,title,content) VALUES
('shipping','Delivery time','Standard delivery takes 4-7 days across India. Orders are dispatched within 2 days.'),
('shipping','Charges','Shipping is free for orders of Rs 999 or more; otherwise Rs 79.'),
('returns','Return window','Unused products can be returned within 14 days of delivery with original packaging.'),
('returns','Exclusions','Opened earbuds cannot be returned for hygiene reasons unless damaged or defective.'),
('returns','Damaged items','Report damaged or wrong items within 48 hours of delivery with the order ID and photos. Support reviews and offers a replacement or refund.'),
('returns','Refunds','Refunds go to the original payment method within 5-7 business days after inspection. COD orders are refunded by bank transfer.'),
('faq','Payment methods','UPI, debit and credit cards, net banking and cash on delivery.'),
('faq','Cancellation','Orders can be cancelled before they are shipped.'),
('faq','Warranty','Electronics carry a 1 year manufacturer warranty.');
