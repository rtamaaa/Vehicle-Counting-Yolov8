-- ================================================
-- DATABASE SCHEMA FOR VEHICLE COUNTING SYSTEM
-- ================================================

CREATE DATABASE IF NOT EXISTS traffic_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE traffic_db;

-- ================================================
-- TABLE: users
-- ================================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    is_admin BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME NULL,
    INDEX idx_users_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLE: detections
-- ================================================
CREATE TABLE IF NOT EXISTS detections (
    id INT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    frame_number INT NOT NULL,
    track_id INT NULL,
    vehicle_class VARCHAR(50) NOT NULL,
    confidence DOUBLE NOT NULL,
    bbox_x1 DOUBLE NOT NULL,
    bbox_y1 DOUBLE NOT NULL,
    bbox_x2 DOUBLE NOT NULL,
    bbox_y2 DOUBLE NOT NULL,
    source VARCHAR(255) NULL,
    INDEX idx_detections_time (timestamp),
    INDEX idx_detections_class (vehicle_class)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLE: vehicle_counts
-- Aggregated counts with breakdown by direction and vehicle class
-- ================================================
CREATE TABLE IF NOT EXISTS vehicle_counts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    source VARCHAR(255) NULL,
    total_count INT NOT NULL DEFAULT 0,
    count_up INT NOT NULL DEFAULT 0,
    count_down INT NOT NULL DEFAULT 0,
    details JSON NOT NULL,
    INDEX idx_vehicle_counts_time (timestamp),
    INDEX idx_vehicle_counts_date (DATE(timestamp))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLE: detection_data (for DataTables/dashboard)
-- ================================================
CREATE TABLE IF NOT EXISTS detection_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tanggal DATE NOT NULL,
    waktu DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    jenis_kendaraan VARCHAR(100) NOT NULL,
    arah VARCHAR(20) NOT NULL,
    confidence DOUBLE NOT NULL DEFAULT 0,
    jumlah INT NOT NULL DEFAULT 1,
    INDEX idx_detection_data_date (tanggal),
    INDEX idx_detection_data_vehicle (jenis_kendaraan)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
