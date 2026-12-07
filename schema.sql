CREATE DATABASE IF NOT EXISTS library_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE library_db;

CREATE TABLE IF NOT EXISTS admins (
  admin_id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(100) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
  category_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS students (
  student_id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  phone VARCHAR(20),
  course VARCHAR(80),
  status ENUM('Active','Inactive') NOT NULL DEFAULT 'Active',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS books (
  book_id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(180) NOT NULL,
  author VARCHAR(120) NOT NULL,
  isbn VARCHAR(20) UNIQUE,
  category_id INT,
  publisher VARCHAR(120),
  total_copies INT NOT NULL DEFAULT 0,
  copies_available INT NOT NULL DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_book_category FOREIGN KEY(category_id) REFERENCES categories(category_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  CONSTRAINT chk_book_copies CHECK(total_copies >= 0 AND copies_available >= 0 AND copies_available <= total_copies)
);

CREATE TABLE IF NOT EXISTS transactions (
  transaction_id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  book_id INT NOT NULL,
  issue_date DATE NOT NULL,
  due_date DATE NOT NULL,
  return_date DATE NULL,
  status ENUM('Issued','Returned') NOT NULL DEFAULT 'Issued',
  fine_amount DECIMAL(8,2) NOT NULL DEFAULT 0.00,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_tx_student FOREIGN KEY(student_id) REFERENCES students(student_id),
  CONSTRAINT fk_tx_book FOREIGN KEY(book_id) REFERENCES books(book_id),
  CONSTRAINT chk_tx_dates CHECK(due_date >= issue_date),
  INDEX idx_tx_status_due(status,due_date),
  INDEX idx_tx_student(student_id)
);

INSERT IGNORE INTO categories(name) VALUES
('Computer Science'),('Fiction'),('Science'),('Mathematics'),('History'),('Business');

-- Demo admin is created by setup_admin.py (password is hashed).
INSERT IGNORE INTO students(full_name,email,phone,course) VALUES
('Aarav Patel','aarav@example.com','9876500001','Information Technology'),
('Diya Shah','diya@example.com','9876500002','Computer Engineering');

INSERT IGNORE INTO books(title,author,isbn,category_id,publisher,total_copies,copies_available)
SELECT 'Database System Concepts','Abraham Silberschatz','9780078022159',category_id,'McGraw Hill',5,5
FROM categories WHERE name='Computer Science';
INSERT IGNORE INTO books(title,author,isbn,category_id,publisher,total_copies,copies_available)
SELECT 'The Alchemist','Paulo Coelho','9780061122415',category_id,'HarperOne',3,3
FROM categories WHERE name='Fiction';
