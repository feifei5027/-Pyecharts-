CREATE DATABASE IF NOT EXISTS petviz DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE petviz;

CREATE TABLE IF NOT EXISTS pet_consumption (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  category VARCHAR(64) NOT NULL COMMENT '消费品类',
  amount DECIMAL(12,2) NOT NULL COMMENT '消费金额',
  region VARCHAR(64) NOT NULL COMMENT '地区',
  date DATE NOT NULL COMMENT '消费时间',
  pet_type VARCHAR(64) NOT NULL COMMENT '宠物类型',
  user_age INT UNSIGNED NOT NULL COMMENT '用户年龄',
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) COMMENT '创建时间',
  INDEX idx_region (region),
  INDEX idx_date (date),
  INDEX idx_category (category),
  INDEX idx_pet_type (pet_type),
  INDEX idx_user_age (user_age)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宠物消费数据';

CREATE TABLE IF NOT EXISTS upload_history (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  file_name VARCHAR(255) NOT NULL,
  upload_time DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  record_count INT UNSIGNED NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='导入历史';

CREATE TABLE IF NOT EXISTS dashboard_layout (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id INT UNSIGNED NOT NULL,
  layout_config JSON NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='看板布局';
