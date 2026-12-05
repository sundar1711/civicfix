-- VHNSNC Complaint Portal - MySQL Database Schema
-- NOTE: All CREATE TABLE statements use IF NOT EXISTS so this script is safe
-- to run on every startup WITHOUT wiping existing data.


-- 1. Users table (Students, Teaching Staff, Non-Teaching Staff)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    user_type ENUM('Student', 'Teaching Staff', 'Non-Teaching Staff') NOT NULL,
    roll_number VARCHAR(50) DEFAULT NULL,
    class_name VARCHAR(100) DEFAULT NULL,
    department VARCHAR(150) DEFAULT NULL,
    designation VARCHAR(150) DEFAULT NULL,
    contact VARCHAR(20) DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. Admins table
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 3. Maintenance Staff table
CREATE TABLE IF NOT EXISTS staff (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(150) DEFAULT NULL,
    category VARCHAR(100) NOT NULL,
    current_workload INT DEFAULT 0,
    availability TINYINT(1) DEFAULT 1,
    location VARCHAR(150) DEFAULT 'Main Campus',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 4. Complaints table
CREATE TABLE IF NOT EXISTS complaints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(100) NOT NULL,
    priority ENUM('Critical', 'High', 'Medium', 'Low') NOT NULL,
    location VARCHAR(150) NOT NULL,
    image_path VARCHAR(255) DEFAULT NULL,
    status ENUM('New', 'Assigned', 'In-Progress', 'Waiting for Confirmation', 'Resolved & Confirmed', 'Overdue') DEFAULT 'New',
    assigned_staff_id INT DEFAULT NULL,
    suggested_action TEXT DEFAULT NULL,
    assignment_reason TEXT DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    target_resolution_time DATETIME NOT NULL,
    resolved_at DATETIME DEFAULT NULL,
    is_overdue TINYINT(1) DEFAULT 0,
    confirmation_status VARCHAR(50) DEFAULT 'Pending',
    user_rating INT DEFAULT NULL,
    user_feedback TEXT DEFAULT NULL,
    confirmed_at DATETIME DEFAULT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_staff_id) REFERENCES staff(id) ON DELETE SET NULL
);

-- 5. Complaint Duplicates table
CREATE TABLE IF NOT EXISTS complaint_duplicates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    primary_complaint_id INT NOT NULL,
    duplicate_complaint_id INT NOT NULL,
    similarity_score FLOAT NOT NULL,
    merged_by_admin TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (primary_complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (duplicate_complaint_id) REFERENCES complaints(id) ON DELETE CASCADE
);

-- 6. Status Change Log table
CREATE TABLE IF NOT EXISTS status_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_id INT NOT NULL,
    old_status VARCHAR(50) NOT NULL,
    new_status VARCHAR(50) NOT NULL,
    changed_by VARCHAR(150) DEFAULT 'System',
    changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE
);

-- 7. Chatbot Logs table
CREATE TABLE IF NOT EXISTS chat_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT DEFAULT NULL,
    user_role VARCHAR(50) DEFAULT 'User',
    message TEXT NOT NULL,
    reply TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
