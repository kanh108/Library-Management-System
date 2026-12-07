from datetime import date, timedelta
from functools import wraps
import os
import mysql.connector
from mysql.connector import Error
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")

def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "library_db")
    )

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return redirect(url_for("dashboard" if "admin_id" in session else "login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM admins WHERE username=%s", (username,))
        admin = cur.fetchone()
        cur.close(); db.close()
        if admin and check_password_hash(admin["password_hash"], password):
            session["admin_id"] = admin["admin_id"]
            session["admin_name"] = admin["full_name"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT COUNT(*) total FROM books"); total_books = cur.fetchone()["total"]
    cur.execute("SELECT COALESCE(SUM(copies_available),0) total FROM books"); available = cur.fetchone()["total"]
    cur.execute("SELECT COUNT(*) total FROM students WHERE status='Active'"); students = cur.fetchone()["total"]
    cur.execute("SELECT COUNT(*) total FROM transactions WHERE status='Issued'"); issued = cur.fetchone()["total"]
    cur.execute("SELECT COUNT(*) total FROM transactions WHERE status='Issued' AND due_date < CURDATE()"); overdue = cur.fetchone()["total"]
    cur.execute("""SELECT t.transaction_id, s.full_name student, b.title book, t.issue_date, t.due_date
                   FROM transactions t JOIN students s ON s.student_id=t.student_id
                   JOIN books b ON b.book_id=t.book_id ORDER BY t.created_at DESC LIMIT 7""")
    recent = cur.fetchall()
    cur.close(); db.close()
    return render_template("dashboard.html", stats=[total_books, available, students, issued, overdue], recent=recent, today=date.today())

@app.route("/books", methods=["GET", "POST"])
@login_required
def books():
    db = get_db(); cur = db.cursor(dictionary=True)
    if request.method == "POST":
        title=request.form["title"].strip(); author=request.form["author"].strip()
        isbn=request.form.get("isbn","").strip() or None
        category_id=request.form.get("category_id") or None
        publisher=request.form.get("publisher","").strip() or None
        total=int(request.form["total_copies"])
        if total < 0:
            flash("Copies cannot be negative.", "danger")
        else:
            cur.execute("""INSERT INTO books(title,author,isbn,category_id,publisher,total_copies,copies_available)
                           VALUES(%s,%s,%s,%s,%s,%s,%s)""",
                        (title,author,isbn,category_id,publisher,total,total))
            db.commit(); flash("Book added successfully.", "success")
        cur.close(); db.close(); return redirect(url_for("books"))
    q=request.args.get("q","").strip()
    cur.execute("SELECT category_id,name FROM categories ORDER BY name"); categories=cur.fetchall()
    cur.execute("""SELECT b.*, c.name category FROM books b LEFT JOIN categories c ON c.category_id=b.category_id
                   WHERE b.title LIKE %s OR b.author LIKE %s OR COALESCE(b.isbn,'') LIKE %s ORDER BY b.title""",
                (f"%{q}%",f"%{q}%",f"%{q}%"))
    rows=cur.fetchall(); cur.close(); db.close()
    return render_template("books.html", books=rows, categories=categories, q=q)

@app.route("/books/delete/<int:book_id>", methods=["POST"])
@login_required
def delete_book(book_id):
    db=get_db(); cur=db.cursor()
    cur.execute("SELECT COUNT(*) FROM transactions WHERE book_id=%s AND status='Issued'",(book_id,))
    if cur.fetchone()[0]:
        flash("Cannot delete a book that is currently issued.", "danger")
    else:
        cur.execute("DELETE FROM books WHERE book_id=%s",(book_id,)); db.commit()
        flash("Book deleted.", "success")
    cur.close(); db.close(); return redirect(url_for("books"))

@app.route("/students", methods=["GET","POST"])
@login_required
def students():
    db=get_db(); cur=db.cursor(dictionary=True)
    if request.method=="POST":
        cur.execute("""INSERT INTO students(full_name,email,phone,course)
                       VALUES(%s,%s,%s,%s)""",
                    (request.form["full_name"].strip(),request.form["email"].strip(),
                     request.form.get("phone","").strip() or None,request.form.get("course","").strip() or None))
        db.commit(); flash("Student registered.", "success")
        cur.close(); db.close(); return redirect(url_for("students"))
    q=request.args.get("q","").strip()
    cur.execute("""SELECT * FROM students WHERE full_name LIKE %s OR email LIKE %s ORDER BY full_name""",
                (f"%{q}%",f"%{q}%"))
    rows=cur.fetchall(); cur.close(); db.close()
    return render_template("students.html", students=rows, q=q)

@app.route("/students/status/<int:student_id>", methods=["POST"])
@login_required
def student_status(student_id):
    db=get_db(); cur=db.cursor()
    cur.execute("UPDATE students SET status=IF(status='Active','Inactive','Active') WHERE student_id=%s",(student_id,))
    db.commit(); cur.close(); db.close()
    flash("Student status updated.", "success"); return redirect(url_for("students"))

@app.route("/issue", methods=["GET","POST"])
@login_required
def issue():
    db=get_db(); cur=db.cursor(dictionary=True)
    if request.method=="POST":
        student_id=int(request.form["student_id"]); book_id=int(request.form["book_id"])
        issue_date=date.today(); due_date=issue_date+timedelta(days=14)
        cur.execute("SELECT status FROM students WHERE student_id=%s",(student_id,)); student=cur.fetchone()
        cur.execute("SELECT copies_available FROM books WHERE book_id=%s FOR UPDATE",(book_id,)); book=cur.fetchone()
        cur.execute("SELECT COUNT(*) count FROM transactions WHERE student_id=%s AND status='Issued'",(student_id,))
        active=cur.fetchone()["count"]
        if not student or student["status"]!="Active":
            flash("Select an active student.", "danger")
        elif not book or book["copies_available"] < 1:
            flash("No copies are currently available.", "danger")
        elif active >= 3:
            flash("A student can hold a maximum of 3 books at a time.", "danger")
        else:
            cur.execute("""INSERT INTO transactions(student_id,book_id,issue_date,due_date,status)
                           VALUES(%s,%s,%s,%s,'Issued')""",(student_id,book_id,issue_date,due_date))
            cur.execute("UPDATE books SET copies_available=copies_available-1 WHERE book_id=%s",(book_id,))
            db.commit(); flash("Book issued. Due date: "+due_date.strftime("%d %b %Y"), "success")
        cur.close(); db.close(); return redirect(url_for("issue"))
    cur.execute("SELECT student_id,full_name,email FROM students WHERE status='Active' ORDER BY full_name"); student_rows=cur.fetchall()
    cur.execute("SELECT book_id,title,author,copies_available FROM books WHERE copies_available>0 ORDER BY title"); book_rows=cur.fetchall()
    cur.execute("""SELECT t.transaction_id,s.full_name student,b.title book,t.issue_date,t.due_date
                   FROM transactions t JOIN students s ON s.student_id=t.student_id JOIN books b ON b.book_id=t.book_id
                   WHERE t.status='Issued' ORDER BY t.due_date""")
    active=cur.fetchall()
    cur.close(); db.close()
    return render_template("issue.html", students=student_rows, books=book_rows, active=active, today=date.today())

@app.route("/return/<int:transaction_id>", methods=["POST"])
@login_required
def return_book(transaction_id):
    db=get_db(); cur=db.cursor(dictionary=True)
    cur.execute("SELECT * FROM transactions WHERE transaction_id=%s AND status='Issued' FOR UPDATE",(transaction_id,))
    tx=cur.fetchone()
    if tx:
        returned=date.today()
        overdue=max(0,(returned-tx["due_date"]).days)
        fine=overdue*5
        cur.execute("UPDATE transactions SET status='Returned',return_date=%s,fine_amount=%s WHERE transaction_id=%s",
                    (returned,fine,transaction_id))
        cur.execute("UPDATE books SET copies_available=copies_available+1 WHERE book_id=%s",(tx["book_id"],))
        db.commit()
        flash(f"Book returned. Fine: ₹{fine:.2f}", "success")
    else:
        flash("This transaction is already returned or does not exist.", "danger")
    cur.close(); db.close(); return redirect(url_for("issue"))

@app.route("/reports")
@login_required
def reports():
    db=get_db(); cur=db.cursor(dictionary=True)
    cur.execute("""SELECT t.transaction_id,s.full_name student,b.title book,t.issue_date,t.due_date,
                   t.return_date,t.status,t.fine_amount,
                   IF(t.status='Issued' AND t.due_date<CURDATE(), 'Overdue', t.status) display_status
                   FROM transactions t JOIN students s ON s.student_id=t.student_id
                   JOIN books b ON b.book_id=t.book_id ORDER BY t.created_at DESC""")
    rows=cur.fetchall(); cur.close(); db.close()
    return render_template("reports.html", rows=rows)

if __name__ == "__main__":
    app.run(debug=True)
