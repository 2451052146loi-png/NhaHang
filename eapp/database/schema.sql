CREATE DATABASE IF NOT EXISTS restaurant_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE restaurant_db;

CREATE TABLE role (
  id   INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(20)  NOT NULL UNIQUE,
  name VARCHAR(100) NOT NULL
);

CREATE TABLE staff (
  id        INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL,
  username  VARCHAR(50)  NOT NULL UNIQUE,
  password  VARCHAR(255) NOT NULL,
  role_id   INT NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT fk_staff_role FOREIGN KEY (role_id) REFERENCES role(id)
);

CREATE TABLE dining_table (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  table_number VARCHAR(10) NOT NULL UNIQUE,
  status       VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE'  -- AVAILABLE, OCCUPIED
);

CREATE TABLE category (
  id   INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE dish (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  name        VARCHAR(150)  NOT NULL,
  price       DECIMAL(12,2) NOT NULL,
  status      VARCHAR(20)   NOT NULL DEFAULT 'AVAILABLE',  -- AVAILABLE, UNAVAILABLE
  category_id INT NOT NULL,
  CONSTRAINT chk_dish_price CHECK (price > 0),
  CONSTRAINT fk_dish_category FOREIGN KEY (category_id) REFERENCES category(id)
);

CREATE TABLE policy (
  id                 INT AUTO_INCREMENT PRIMARY KEY,
  vat_rate           DECIMAL(5,4)  NOT NULL,     -- 0.1000 = 10%
  discount_rate      DECIMAL(5,4)  NOT NULL,     -- 0.0500 = 5%
  discount_threshold DECIMAL(12,2) NOT NULL      -- 500000
);

CREATE TABLE `order` (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status        VARCHAR(20) NOT NULL DEFAULT 'OPEN',  -- OPEN, PAID
  table_id      INT NOT NULL,
  staff_id      INT NOT NULL,

  -- Rule "each table has at most 1 open order": only OPEN orders have a value,
  -- other orders are NULL so they do not trigger the unique constraint.
  open_table_id INT GENERATED ALWAYS AS
                (IF(status = 'OPEN', table_id, NULL)) STORED,
  UNIQUE KEY uq_one_open_order_per_table (open_table_id),

  CONSTRAINT fk_order_table FOREIGN KEY (table_id) REFERENCES dining_table(id),
  CONSTRAINT fk_order_staff FOREIGN KEY (staff_id) REFERENCES staff(id)
);

CREATE TABLE order_detail (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  order_id       INT NOT NULL,
  dish_id        INT NOT NULL,
  quantity       INT NOT NULL,
  unit_price     DECIMAL(12,2) NOT NULL,
  note           VARCHAR(255),
  cooking_status VARCHAR(20) NOT NULL DEFAULT 'PENDING',  -- PENDING, COOKING, COMPLETED
  subtotal       DECIMAL(14,2) GENERATED ALWAYS AS (quantity * unit_price) STORED,

  -- Rule "no duplicate dishes per order": each (order, dish) pair has only 1 row
  UNIQUE KEY uq_order_dish (order_id, dish_id),
  CONSTRAINT chk_detail_quantity CHECK (quantity > 0),
  CONSTRAINT fk_detail_order FOREIGN KEY (order_id) REFERENCES `order`(id) ON DELETE CASCADE,
  CONSTRAINT fk_detail_dish  FOREIGN KEY (dish_id) REFERENCES dish(id),
  INDEX idx_detail_cooking_status (cooking_status)
);

CREATE TABLE invoice (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  paid_at         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  subtotal        DECIMAL(14,2) NOT NULL,
  discount_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  vat_amount      DECIMAL(14,2) NOT NULL DEFAULT 0,
  total_amount    DECIMAL(14,2) NOT NULL,
  order_id        INT NOT NULL UNIQUE,           -- 1 order has at most 1 invoice
  staff_id        INT NOT NULL,
  policy_id       INT NOT NULL,
  CONSTRAINT fk_invoice_order  FOREIGN KEY (order_id)  REFERENCES `order`(id),
  CONSTRAINT fk_invoice_staff  FOREIGN KEY (staff_id)  REFERENCES staff(id),
  CONSTRAINT fk_invoice_policy FOREIGN KEY (policy_id) REFERENCES policy(id),
  INDEX idx_invoice_paid_at (paid_at)
);

CREATE TABLE notification (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  message         VARCHAR(255) NOT NULL,
  created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  is_read         BOOLEAN NOT NULL DEFAULT FALSE,
  order_detail_id INT NOT NULL,
  recipient_id    INT NOT NULL,
  CONSTRAINT fk_notif_detail    FOREIGN KEY (order_detail_id) REFERENCES order_detail(id) ON DELETE CASCADE,
  CONSTRAINT fk_notif_recipient FOREIGN KEY (recipient_id)    REFERENCES staff(id),
  INDEX idx_notif_unread (recipient_id, is_read)
);
