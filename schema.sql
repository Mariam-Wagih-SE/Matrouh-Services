-- MySQL 8+ schema. Application startup also creates these tables automatically.
CREATE DATABASE IF NOT EXISTS matrouh_services
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE matrouh_services;

CREATE TABLE IF NOT EXISTS services (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(180) NOT NULL,
  category VARCHAR(80) NOT NULL,
  description TEXT NOT NULL,
  required_documents JSON NOT NULL,
  application_steps JSON NOT NULL,
  office VARCHAR(240) NOT NULL DEFAULT '',
  contact VARCHAR(120) NOT NULL DEFAULT '',
  working_hours VARCHAR(120) NOT NULL DEFAULT '',
  official_source VARCHAR(500) NOT NULL DEFAULT '',
  is_verified BOOLEAN NOT NULL DEFAULT FALSE,
  is_demo BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX ix_services_title (title),
  INDEX ix_services_category (category)
);

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(80) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(30) NOT NULL DEFAULT 'admin',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reports (
  id INT AUTO_INCREMENT PRIMARY KEY,
  tracking_number VARCHAR(24) NOT NULL UNIQUE,
  citizen_name VARCHAR(120) NULL,
  phone VARCHAR(30) NULL,
  location_name VARCHAR(100) NOT NULL,
  category VARCHAR(80) NOT NULL,
  description TEXT NOT NULL,
  image_path VARCHAR(255) NULL,
  latitude DOUBLE NULL,
  longitude DOUBLE NULL,
  status VARCHAR(30) NOT NULL DEFAULT 'new',
  priority VARCHAR(20) NOT NULL DEFAULT 'normal',
  assigned_department VARCHAR(120) NULL,
  internal_note TEXT NULL,
  ai_category VARCHAR(80) NULL,
  ai_summary TEXT NULL,
  ai_priority VARCHAR(20) NULL,
  ai_department VARCHAR(120) NULL,
  ai_reason TEXT NULL,
  ai_confidence FLOAT NULL,
  ai_recommended_action TEXT NULL,
  ai_mode VARCHAR(30) NULL,
  ai_status VARCHAR(30) NULL,
  ai_approved BOOLEAN NOT NULL DEFAULT FALSE,
  ai_review_decision VARCHAR(30) NULL,
  is_demo BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX ix_reports_location_name (location_name),
  INDEX ix_reports_category (category),
  INDEX ix_reports_status (status)
);

CREATE TABLE IF NOT EXISTS report_internal_notes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  note TEXT NOT NULL,
  changed_by VARCHAR(80) NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_report_internal_notes_report_id (report_id),
  CONSTRAINT fk_internal_note_report FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS report_ai_reviews (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  decision VARCHAR(30) NOT NULL,
  category VARCHAR(80) NULL,
  priority VARCHAR(20) NULL,
  department VARCHAR(120) NULL,
  note VARCHAR(500) NOT NULL DEFAULT '',
  changed_by VARCHAR(80) NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX ix_report_ai_reviews_report_id (report_id),
  CONSTRAINT fk_ai_review_report FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS report_status_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  status VARCHAR(30) NOT NULL,
  note VARCHAR(240) NOT NULL DEFAULT '',
  changed_by VARCHAR(80) NOT NULL DEFAULT 'system',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_history_report FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS places (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(180) NOT NULL,
  category VARCHAR(80) NOT NULL,
  location_name VARCHAR(100) NOT NULL,
  description TEXT NOT NULL,
  highlights JSON NOT NULL,
  facilities JSON NOT NULL,
  best_time VARCHAR(180) NOT NULL DEFAULT '',
  official_source VARCHAR(500) NOT NULL DEFAULT '',
  is_verified BOOLEAN NOT NULL DEFAULT FALSE,
  is_demo BOOLEAN NOT NULL DEFAULT TRUE,
  latitude DOUBLE NULL,
  longitude DOUBLE NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX ix_places_name (name),
  INDEX ix_places_category (category),
  INDEX ix_places_location_name (location_name)
);
