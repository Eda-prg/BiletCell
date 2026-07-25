-- ============================================================
-- BiletCell — MySQL DDL Schema (3NF Normalize)
-- Turkcell CodeNight 2026
-- ============================================================

CREATE DATABASE IF NOT EXISTS biletcell CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE biletcell;

-- ─── Users ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    surname VARCHAR(100),
    email VARCHAR(150) UNIQUE,
    birth_date VARCHAR(20),
    interests TEXT,
    role ENUM('CUSTOMER','ORGANIZER','ADMIN') NOT NULL DEFAULT 'CUSTOMER',
    is_turkcell_subscriber BOOLEAN NOT NULL DEFAULT TRUE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    hashed_password VARCHAR(255),
    otp_code VARCHAR(10),
    otp_verified BOOLEAN NOT NULL DEFAULT FALSE,
    refresh_token TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_users_phone (phone),
    INDEX idx_users_role (role)
) ENGINE=InnoDB;

-- ─── Venues ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS venues (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    city VARCHAR(100) NOT NULL,
    address TEXT,
    capacity INT DEFAULT 0,
    image_url VARCHAR(500),
    INDEX idx_venues_city (city)
) ENGINE=InnoDB;

-- ─── Sectors ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sectors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    venue_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    sector_type ENUM('VIP','KAT1','KAT2','BALKON','GENEL') NOT NULL DEFAULT 'GENEL',
    row_count INT DEFAULT 10,
    seat_per_row INT DEFAULT 10,
    color_code VARCHAR(20) DEFAULT '#4CAF50',
    FOREIGN KEY (venue_id) REFERENCES venues(id) ON DELETE CASCADE,
    INDEX idx_sectors_venue (venue_id)
) ENGINE=InnoDB;

-- ─── Events ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    category ENUM('CONCERT','THEATRE','SPORTS','CONFERENCE','FESTIVAL','STANDUP','OTHER') NOT NULL,
    venue_id INT NOT NULL,
    organizer_id INT NOT NULL,
    event_date DATETIME NOT NULL,
    status ENUM('UPCOMING','ON_SALE','SOLD_OUT','DONE','CANCELLED') NOT NULL DEFAULT 'UPCOMING',
    cover_image VARCHAR(500),
    base_price DECIMAL(10,2) DEFAULT 0,
    min_price DECIMAL(10,2) DEFAULT 0,
    max_price DECIMAL(10,2) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (venue_id) REFERENCES venues(id),
    FOREIGN KEY (organizer_id) REFERENCES users(id),
    INDEX idx_events_category (category),
    INDEX idx_events_status (status),
    INDEX idx_events_date (event_date)
) ENGINE=InnoDB;

-- ─── Event Sectors (pricing per sector per event) ───────────
CREATE TABLE IF NOT EXISTS event_sectors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_id INT NOT NULL,
    sector_id INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
    FOREIGN KEY (sector_id) REFERENCES sectors(id),
    UNIQUE KEY uk_event_sector (event_id, sector_id)
) ENGINE=InnoDB;

-- ─── Seats ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS seats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sector_id INT NOT NULL,
    row_number INT NOT NULL,
    seat_number INT NOT NULL,
    label VARCHAR(20) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    FOREIGN KEY (sector_id) REFERENCES sectors(id) ON DELETE CASCADE,
    INDEX idx_seats_sector (sector_id),
    UNIQUE KEY uk_seat_in_sector (sector_id, row_number, seat_number)
) ENGINE=InnoDB;

-- ─── Seat Locks (5-minute concurrency control) ──────────────
CREATE TABLE IF NOT EXISTS seat_locks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    seat_id INT NOT NULL,
    event_id INT NOT NULL,
    user_id INT NOT NULL,
    locked_until DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (seat_id) REFERENCES seats(id) ON DELETE CASCADE,
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_locks_seat_event (seat_id, event_id),
    INDEX idx_locks_expiry (locked_until)
) ENGINE=InnoDB;

-- ─── Orders ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    event_id INT NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    discount_amount DECIMAL(10,2) DEFAULT 0,
    final_amount DECIMAL(10,2) NOT NULL,
    status ENUM('PENDING','COMPLETED','CANCELLED','REFUNDED') NOT NULL DEFAULT 'PENDING',
    payment_transaction_id VARCHAR(100),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (event_id) REFERENCES events(id),
    INDEX idx_orders_user (user_id),
    INDEX idx_orders_event (event_id),
    INDEX idx_orders_status (status)
) ENGINE=InnoDB;

-- ─── Tickets ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    seat_id INT NOT NULL,
    event_id INT NOT NULL,
    qr_code VARCHAR(100) NOT NULL UNIQUE,
    qr_image_base64 LONGTEXT,
    status ENUM('ACTIVE','USED','CANCELLED') NOT NULL DEFAULT 'ACTIVE',
    price DECIMAL(10,2) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (seat_id) REFERENCES seats(id),
    FOREIGN KEY (event_id) REFERENCES events(id),
    INDEX idx_tickets_qr (qr_code),
    INDEX idx_tickets_order (order_id),
    INDEX idx_tickets_event (event_id)
) ENGINE=InnoDB;

-- ─── Payments ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL UNIQUE,
    card_last4 VARCHAR(4),
    card_number_masked VARCHAR(20),
    amount DECIMAL(10,2) NOT NULL,
    status ENUM('PENDING','SUCCESS','FAILED') NOT NULL DEFAULT 'PENDING',
    transaction_id VARCHAR(100) UNIQUE,
    failure_reason VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    INDEX idx_payments_transaction (transaction_id)
) ENGINE=InnoDB;
