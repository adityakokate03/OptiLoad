-- OptiLoad — MySQL schema
-- Apply with: mysql -u root -p optiload_db < schema.sql
-- (SQLAlchemy will also create these automatically on first run against
--  DATABASE_URL if you'd rather skip running this by hand.)

CREATE DATABASE IF NOT EXISTS optiload_db CHARACTER SET utf8mb4;
USE optiload_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') NOT NULL DEFAULT 'user',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS containers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    length_cm DECIMAL(8,2) NOT NULL,
    width_cm DECIMAL(8,2) NOT NULL,
    height_cm DECIMAL(8,2) NOT NULL,
    max_weight_kg DECIMAL(10,2) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_containers_user (user_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS cartons (
    id INT AUTO_INCREMENT PRIMARY KEY,
    container_id INT NOT NULL,
    label VARCHAR(100) NOT NULL,
    length_cm DECIMAL(8,2) NOT NULL,
    width_cm DECIMAL(8,2) NOT NULL,
    height_cm DECIMAL(8,2) NOT NULL,
    weight_kg DECIMAL(8,2) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    allow_rotation BOOLEAN NOT NULL DEFAULT TRUE,
    FOREIGN KEY (container_id) REFERENCES containers(id) ON DELETE CASCADE,
    INDEX idx_cartons_container (container_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS optimization_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    container_id INT NOT NULL,
    utilization_percent DECIMAL(5,2) NOT NULL,
    remaining_volume_cm3 DECIMAL(14,2) NOT NULL,
    total_cartons_placed INT NOT NULL DEFAULT 0,
    total_cartons_unplaced INT NOT NULL DEFAULT 0,
    total_weight_kg DECIMAL(10,2) NOT NULL DEFAULT 0,
    efficiency_score DECIMAL(5,2) NOT NULL DEFAULT 0,
    algorithm VARCHAR(50) NOT NULL DEFAULT 'extreme-point-ffd',
    run_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (container_id) REFERENCES containers(id) ON DELETE CASCADE,
    INDEX idx_results_user (user_id),
    INDEX idx_results_container (container_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS optimization_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    result_id INT NOT NULL,
    carton_id INT NULL,
    label VARCHAR(100) NOT NULL,
    length_cm DECIMAL(8,2) NOT NULL,
    width_cm DECIMAL(8,2) NOT NULL,
    height_cm DECIMAL(8,2) NOT NULL,
    position_x DECIMAL(8,2) NULL,
    position_y DECIMAL(8,2) NULL,
    position_z DECIMAL(8,2) NULL,
    placed BOOLEAN NOT NULL DEFAULT FALSE,
    FOREIGN KEY (result_id) REFERENCES optimization_results(id) ON DELETE CASCADE,
    FOREIGN KEY (carton_id) REFERENCES cartons(id) ON DELETE SET NULL,
    INDEX idx_items_result (result_id)
) ENGINE=InnoDB;
