# LibraryDesk — Library Management System (DBMS Project)

A full-stack college DBMS project using **Python Flask + MySQL + HTML/CSS/JavaScript**.

## Features
- Admin login (password stored as a Werkzeug hash)
- Dashboard: book titles, available copies, active students, current loans
- Book catalogue: add, search and delete books
- Student management: register, search, activate/deactivate
- Issue/return workflow with stock updates
- 14-day loan period, maximum 3 active loans per student
- Fine: ₹5 per overdue day, calculated on return
- Transaction history/report page
- MySQL foreign keys, unique constraints, check constraints and indexes

## Requirements
- Python 3.10+
- MySQL Server 8.0+
- MySQL Workbench (optional, for running SQL visually)

## Setup (Windows)
1. Install and start MySQL Server. Remember the MySQL password.
2. Extract this project folder.
3. Open Command Prompt in the project folder.
4. Create a virtual environment:
   ```bash
   py -m venv venv
   venv\Scripts\activate
   ```
5. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
6. Copy `.env.example` to `.env`, then edit `DB_PASSWORD` with your MySQL password. Keep `DB_NAME=library_db`.
7. Run the schema in MySQL Workbench:
   - Open `schema.sql`
   - Execute the whole script.
8. Create the demo admin:
   ```bash
   python setup_admin.py
   ```
9. Start the app:
   ```bash
   python app.py
   ```
10. Open `http://127.0.0.1:5000` in your browser.

### Demo login
- Username: `admin`
- Password: `Admin@123`

Change the demo password before using the project beyond a classroom demo. Do not deploy the Flask development server publicly.

## Project structure
```text
library_management_system/
├── app.py
├── schema.sql
├── setup_admin.py
├── requirements.txt
├── .env.example
├── README.md
├── DOCUMENTATION.md
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── books.html
│   ├── students.html
│   ├── issue.html
│   └── reports.html
└── static/
    ├── style.css
    └── app.js
```

## Business rules
1. Only active students can borrow books.
2. A student can have at most 3 active loans at one time.
3. A loan is due 14 days after issue.
4. A book cannot be issued if no copy is available.
5. A return increases available stock by one.
6. Fine is ₹5 per day after the due date.
7. A book with an active issue cannot be deleted.

## Important notes
- This is an educational project, not a production library platform.
- For production, add CSRF protection, role-based access, audit logging, stronger validation, database transactions/locking review, backups and secure deployment.
- If MySQL reports an access error, verify `.env` credentials and that the MySQL service is running.
