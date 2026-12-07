# Library Management System — DBMS Documentation

## 1. Introduction
The Library Management System (LibraryDesk) is a web-based application that helps a librarian maintain book records, student records and book lending activity. It replaces manual registers with a relational MySQL database.

## 2. Objectives
- Store book, category and student information systematically.
- Search books and students quickly.
- Record issue and return transactions.
- Maintain available-copy counts.
- Identify overdue books and calculate fines.
- Demonstrate DBMS concepts: keys, relationships, constraints, joins, indexes and normalization.

## 3. Modules
| Module | Description |
|---|---|
| Admin Login | Authenticates the librarian |
| Dashboard | Displays library summary and recent transactions |
| Book Management | Adds, searches and deletes book records |
| Student Management | Registers and manages students |
| Issue & Return | Creates loans, updates stock and calculates fines |
| Reports | Displays complete transaction history |

## 4. ER Diagram

```mermaid
erDiagram
    ADMINS {
        int admin_id PK
        varchar username UK
        varchar password_hash
        varchar full_name
    }
    CATEGORIES {
        int category_id PK
        varchar name UK
    }
    BOOKS {
        int book_id PK
        varchar title
        varchar author
        varchar isbn UK
        int category_id FK
        varchar publisher
        int total_copies
        int copies_available
    }
    STUDENTS {
        int student_id PK
        varchar full_name
        varchar email UK
        varchar phone
        varchar course
        enum status
    }
    TRANSACTIONS {
        int transaction_id PK
        int student_id FK
        int book_id FK
        date issue_date
        date due_date
        date return_date
        enum status
        decimal fine_amount
    }
    CATEGORIES ||--o{ BOOKS : classifies
    STUDENTS ||--o{ TRANSACTIONS : borrows
    BOOKS ||--o{ TRANSACTIONS : appears_in
```

## 5. Relational schema
- ADMINS(**admin_id**, username, password_hash, full_name, created_at)
- CATEGORIES(**category_id**, name)
- STUDENTS(**student_id**, full_name, email, phone, course, status, created_at)
- BOOKS(**book_id**, title, author, isbn, category_id FK, publisher, total_copies, copies_available, created_at)
- TRANSACTIONS(**transaction_id**, student_id FK, book_id FK, issue_date, due_date, return_date, status, fine_amount, created_at)

PK = Primary Key, FK = Foreign Key, UK = Unique Key.

## 6. Normalization
### Unnormalized form (UNF)
A manual register might store student details, book details and repeated loan information in one large table. A student name/email and book title/author would be repeated for every loan, creating update, insertion and deletion anomalies.

### First Normal Form (1NF)
Each field stores one atomic value; each row is uniquely identified. Repeating groups are removed. Every table has a primary key.

### Second Normal Form (2NF)
The tables use single-column primary keys, so every non-key attribute depends on the whole key. Student details, book details and transaction details are separated into their own relations.

### Third Normal Form (3NF)
Non-key attributes depend on the key, the whole key and nothing but the key. Category name is stored in CATEGORIES rather than repeated in BOOKS; transaction rows refer to student_id and book_id rather than copying names and titles. This removes common transitive dependencies.

**Result:** The design is in 3NF for the attributes shown. `copies_available` is a maintained operational count; it must be updated consistently when a loan is issued or returned. In a more advanced design it can be derived from copy-level inventory/loan records.

## 7. SQL queries for DBMS practical/viva

### Create database
```sql
CREATE DATABASE library_db;
USE library_db;
```
(Full table definitions and constraints are in `schema.sql`.)

### Insert a category
```sql
INSERT INTO categories(name) VALUES ('Artificial Intelligence');
```

### Display all books
```sql
SELECT * FROM books;
```

### Search by title or author
```sql
SELECT * FROM books
WHERE title LIKE '%database%' OR author LIKE '%silberschatz%';
```

### Show available books
```sql
SELECT title, author, copies_available
FROM books WHERE copies_available > 0;
```

### Join books with category
```sql
SELECT b.title, b.author, c.name AS category
FROM books b LEFT JOIN categories c
ON b.category_id = c.category_id;
```

### List active loans with student and book
```sql
SELECT t.transaction_id, s.full_name, b.title, t.issue_date, t.due_date
FROM transactions t
JOIN students s ON t.student_id = s.student_id
JOIN books b ON t.book_id = b.book_id
WHERE t.status = 'Issued';
```

### Find overdue loans
```sql
SELECT s.full_name, b.title, t.due_date,
       DATEDIFF(CURDATE(), t.due_date) AS overdue_days
FROM transactions t
JOIN students s ON t.student_id = s.student_id
JOIN books b ON t.book_id = b.book_id
WHERE t.status = 'Issued' AND t.due_date < CURDATE();
```

### Count books by category
```sql
SELECT c.name, COUNT(b.book_id) AS number_of_titles
FROM categories c LEFT JOIN books b
ON c.category_id = b.category_id
GROUP BY c.category_id, c.name;
```

### Total currently issued books
```sql
SELECT COUNT(*) AS issued_count
FROM transactions WHERE status='Issued';
```

### Update a student's course
```sql
UPDATE students SET course='Information Technology'
WHERE student_id=1;
```

### Delete a book (only if it has no active issue)
```sql
DELETE FROM books
WHERE book_id=1
AND NOT EXISTS (
  SELECT 1 FROM transactions
  WHERE book_id=1 AND status='Issued'
);
```

### Fine calculation query (₹5 per overdue day)
```sql
SELECT transaction_id,
       GREATEST(DATEDIFF(CURDATE(), due_date), 0) * 5 AS estimated_fine
FROM transactions
WHERE status='Issued';
```

## 8. Constraints used
- PRIMARY KEY: unique row identity.
- FOREIGN KEY: maintains valid category, student and book references.
- UNIQUE: prevents duplicate usernames, student emails, category names and ISBN values.
- NOT NULL: requires important fields.
- CHECK: prevents invalid copy counts and due dates.
- ENUM: restricts status values.
- INDEX: improves lookup of active/overdue transactions and student loans.

## 9. Sample test cases
| Test | Action | Expected result |
|---|---|---|
| 1 | Login with demo credentials | Dashboard opens |
| 2 | Add a book with 2 copies | Book appears with 2 available |
| 3 | Issue one copy | Available count becomes 1 |
| 4 | Return that copy | Available count becomes 2 |
| 5 | Issue when stock is zero | System rejects issue |
| 6 | Deactivate a student and issue | System rejects issue |
| 7 | Return after due date | Fine is ₹5 per overdue day |
| 8 | Delete book with active loan | System prevents deletion |

## 10. Conclusion
LibraryDesk demonstrates how a relational database can support day-to-day library operations. The application uses normalized tables, primary and foreign keys, constraints, joins and indexes. It provides a practical example of connecting a Flask application to a MySQL database.
