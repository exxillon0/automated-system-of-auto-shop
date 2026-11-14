
CREATE TABLE user (
  user_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(255) NOT NULL,
  phone VARCHAR(32),
  role ENUM('guest','client','admin') NOT NULL DEFAULT 'client',
  is_email_confirmed BOOLEAN NOT NULL DEFAULT FALSE,
  locale ENUM('ru','en') NOT NULL DEFAULT 'ru',
  discount_percent TINYINT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE car (
  car_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  user_id BIGINT NOT NULL,
  vin CHAR(17) NOT NULL UNIQUE,
  model ENUM('Model S','Model 3','Model X','Model Y') NOT NULL,
  year SMALLINT,
  nickname VARCHAR(64),
  CONSTRAINT fk_car_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE category (
  category_id INT AUTO_INCREMENT PRIMARY KEY,
  parent_id INT,
  name_ru VARCHAR(128) NOT NULL,
  name_en VARCHAR(128) NOT NULL,
  CONSTRAINT fk_cat_parent FOREIGN KEY (parent_id) REFERENCES category(category_id)
    ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE part (
  part_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  sku VARCHAR(64) NOT NULL UNIQUE,
  category_id INT NOT NULL,
  name_ru VARCHAR(255) NOT NULL,
  name_en VARCHAR(255) NOT NULL,
  description TEXT,
  part_status ENUM('original','oem','used') NOT NULL,
  needs_coding BOOLEAN NOT NULL DEFAULT FALSE,
  price DECIMAL(10,2) NOT NULL,
  currency CHAR(3) NOT NULL,
  weight_kg DECIMAL(6,2),
  photo_path VARCHAR(255),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_part_category FOREIGN KEY (category_id) REFERENCES category(category_id)
    ON DELETE RESTRICT,
  INDEX idx_part_category (category_id)
) ENGINE=InnoDB;

CREATE TABLE supplier (
  supplier_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(128) NOT NULL,
  contact_email VARCHAR(255),
  contact_phone VARCHAR(32),
  city VARCHAR(64)
) ENGINE=InnoDB;

CREATE TABLE stock_item (
  stock_item_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  part_id BIGINT NOT NULL,
  supplier_id INT NOT NULL,
  warehouse_code VARCHAR(32) NOT NULL,
  quantity INT NOT NULL DEFAULT 0,
  reserved_quantity INT NOT NULL DEFAULT 0,
  CONSTRAINT fk_stock_part FOREIGN KEY (part_id) REFERENCES part(part_id)
    ON DELETE RESTRICT,
  CONSTRAINT fk_stock_supplier FOREIGN KEY (supplier_id) REFERENCES supplier(supplier_id)
    ON DELETE RESTRICT,
  INDEX idx_stock_part (part_id)
) ENGINE=InnoDB;

CREATE TABLE part_compatibility (
  compatibility_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  part_id BIGINT NOT NULL,
  model ENUM('Model S','Model 3','Model X','Model Y') NOT NULL,
  vin_from CHAR(17) NOT NULL,
  vin_to CHAR(17) NOT NULL,
  note VARCHAR(255),
  CONSTRAINT fk_compat_part FOREIGN KEY (part_id) REFERENCES part(part_id)
    ON DELETE CASCADE,
  INDEX idx_compat_lookup (model, vin_from, vin_to)
) ENGINE=InnoDB;

CREATE TABLE cart_item (
  cart_item_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  user_id BIGINT NOT NULL,
  part_id BIGINT NOT NULL,
  quantity INT NOT NULL,
  added_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_cart (user_id, part_id),
  CONSTRAINT fk_cart_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON DELETE CASCADE,
  CONSTRAINT fk_cart_part FOREIGN KEY (part_id) REFERENCES part(part_id)
    ON DELETE CASCADE,
  INDEX idx_cart_user (user_id)
) ENGINE=InnoDB;

CREATE TABLE customer_order (
  order_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  user_id BIGINT NOT NULL,
  status ENUM('new','paid','shipped','delivered','cancelled') NOT NULL DEFAULT 'new',
  total_price DECIMAL(10,2) NOT NULL,
  currency CHAR(3) NOT NULL,
  currency_rate DECIMAL(8,4) NOT NULL,
  shipping_address VARCHAR(255) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_order_user FOREIGN KEY (user_id) REFERENCES user(user_id)
    ON DELETE RESTRICT,
  INDEX idx_order_user_status (user_id, status)
) ENGINE=InnoDB;

CREATE TABLE order_item (
  order_item_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  order_id BIGINT NOT NULL,
  part_id BIGINT NOT NULL,
  quantity INT NOT NULL,
  unit_price DECIMAL(10,2) NOT NULL,
  discount_percent TINYINT NOT NULL DEFAULT 0,
  CONSTRAINT fk_oi_order FOREIGN KEY (order_id) REFERENCES customer_order(order_id)
    ON DELETE CASCADE,
  CONSTRAINT fk_oi_part FOREIGN KEY (part_id) REFERENCES part(part_id)
    ON DELETE RESTRICT,
  INDEX idx_oi_order (order_id)
) ENGINE=InnoDB;

CREATE TABLE currency_rate (
  rate_id INT AUTO_INCREMENT PRIMARY KEY,
  currency CHAR(3) NOT NULL UNIQUE,
  rate_to_base DECIMAL(8,4) NOT NULL,
  updated_at DATETIME NOT NULL
) ENGINE=InnoDB;

CREATE TABLE import_log (
  import_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  file_name VARCHAR(255) NOT NULL,
  file_format ENUM('csv','json','xml') NOT NULL,
  direction ENUM('import','export') NOT NULL,
  entity VARCHAR(64) NOT NULL,
  rows_count INT NOT NULL,
  admin_id BIGINT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_import_admin FOREIGN KEY (admin_id) REFERENCES user(user_id),
  INDEX idx_import_date (created_at)
) ENGINE=InnoDB;

CREATE TABLE report (
  report_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  report_type ENUM('receipt','sales','stock') NOT NULL,
  file_format ENUM('pdf','docx','xlsx') NOT NULL,
  file_path VARCHAR(255) NOT NULL,
  admin_id BIGINT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_report_admin FOREIGN KEY (admin_id) REFERENCES user(user_id)
) ENGINE=InnoDB;
