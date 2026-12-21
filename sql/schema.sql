
-- CareIT Support Database
-- AI-Powered Healthcare IT Support & Analytics

CREATE DATABASE IF NOT EXISTS careit_support
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE careit_support;

-- Applications table
CREATE TABLE IF NOT EXISTS applications (
    application_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

-- Departments table
CREATE TABLE IF NOT EXISTS departments (
    department_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- Support tickets table
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id INT AUTO_INCREMENT PRIMARY KEY,
    application_id INT NOT NULL,
    department_id INT NOT NULL,

    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,

    priority ENUM('Low', 'Medium', 'High', 'Critical')
        NOT NULL DEFAULT 'Medium',

    status ENUM('Open', 'In Progress', 'Resolved', 'Closed')
        NOT NULL DEFAULT 'Open',

    resolution_notes TEXT,

    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    resolved_at DATETIME DEFAULT NULL,

    -- AI-generated recommendations
    ai_category VARCHAR(100),
    ai_suggested_priority ENUM('Low', 'Medium', 'High', 'Critical'),
    ai_recommendations TEXT,

    -- Foreign keys
    FOREIGN KEY (application_id)
        REFERENCES applications(application_id),

    FOREIGN KEY (department_id)
        REFERENCES departments(department_id)
);

CREATE TABLE IF NOT EXISTS users (

    user_id INT AUTO_INCREMENT PRIMARY KEY,

    full_name VARCHAR(100) NOT NULL,

    email VARCHAR(254) NOT NULL,

    password_hash VARCHAR(255) NOT NULL,

    role ENUM(
        'admin',
        'analyst',
        'viewer'
    ) NOT NULL DEFAULT 'viewer',

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    last_login_at TIMESTAMP NULL
        DEFAULT NULL,

    CONSTRAINT uq_users_email UNIQUE (email)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;
