"""
Library Management System
Tools: Python + SQLite (sqlite3 comes built in with Python)
"""

import sqlite3
from datetime import date, datetime

LOAN_DAYS = 14      # days a student can keep a book
FINE_PER_DAY = 2    # fine in rupees per late day

conn = sqlite3.connect("library.db")
cur = conn.cursor()


# ---------- DATABASE SETUP ----------
def create_tables():
    cur.execute("""CREATE TABLE IF NOT EXISTS books (
        book_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        copies INTEGER NOT NULL)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS students (
        student_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        department TEXT NOT NULL)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS issues (
        issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        issue_date TEXT NOT NULL,
        return_date TEXT,
        fine INTEGER DEFAULT 0)""")
    conn.commit()


# ---------- HELPER ----------
def get_int(message):
    """Keep asking until the user types a valid number."""
    while True:
        try:
            return int(input(message))
        except ValueError:
            print("Please enter a number.")


# ---------- BOOKS ----------
def add_book():
    title = input("Book title: ").strip()
    author = input("Author: ").strip()
    copies = get_int("Number of copies: ")
    cur.execute("INSERT INTO books (title, author, copies) VALUES (?, ?, ?)",
                (title, author, copies))
    conn.commit()
    print("Book added.")


def view_books():
    cur.execute("SELECT book_id, title, author, copies FROM books")
    rows = cur.fetchall()
    if not rows:
        print("No books yet.")
        return
    print(f"\n{'ID':<5}{'Title':<30}{'Author':<20}{'Copies':<8}")
    print("-" * 63)
    for r in rows:
        print(f"{r[0]:<5}{r[1]:<30}{r[2]:<20}{r[3]:<8}")


def search_books():
    word = input("Search by title or author: ").strip()
    cur.execute("""SELECT book_id, title, author, copies FROM books
                   WHERE title LIKE ? OR author LIKE ?""",
                (f"%{word}%", f"%{word}%"))
    rows = cur.fetchall()
    if not rows:
        print("No matching books found.")
        return
    for r in rows:
        print(f"ID {r[0]} | {r[1]} by {r[2]} | Copies: {r[3]}")


# ---------- STUDENTS ----------
def add_student():
    name = input("Student name: ").strip()
    dept = input("Department: ").strip()
    cur.execute("INSERT INTO students (name, department) VALUES (?, ?)",
                (name, dept))
    conn.commit()
    print(f"Student registered. Student ID = {cur.lastrowid}")


def view_students():
    cur.execute("SELECT student_id, name, department FROM students")
    rows = cur.fetchall()
    if not rows:
        print("No students yet.")
        return
    print(f"\n{'ID':<5}{'Name':<25}{'Department':<20}")
    print("-" * 50)
    for r in rows:
        print(f"{r[0]:<5}{r[1]:<25}{r[2]:<20}")


# ---------- ISSUE / RETURN ----------
def issue_book():
    book_id = get_int("Book ID: ")
    student_id = get_int("Student ID: ")

    cur.execute("SELECT title, copies FROM books WHERE book_id = ?", (book_id,))
    book = cur.fetchone()
    if book is None:
        print("Book not found.")
        return
    if book[1] <= 0:
        print("Sorry, no copies available right now.")
        return

    cur.execute("SELECT name FROM students WHERE student_id = ?", (student_id,))
    student = cur.fetchone()
    if student is None:
        print("Student not found.")
        return

    today = date.today().isoformat()
    cur.execute("""INSERT INTO issues (book_id, student_id, issue_date)
                   VALUES (?, ?, ?)""", (book_id, student_id, today))
    cur.execute("UPDATE books SET copies = copies - 1 WHERE book_id = ?",
                (book_id,))
    conn.commit()
    print(f"'{book[0]}' issued to {student[0]}. Issue ID = {cur.lastrowid}")
    print(f"Please return within {LOAN_DAYS} days.")


def return_book():
    issue_id = get_int("Issue ID: ")
    cur.execute("""SELECT book_id, issue_date FROM issues
                   WHERE issue_id = ? AND return_date IS NULL""", (issue_id,))
    row = cur.fetchone()
    if row is None:
        print("No active issue found with that ID.")
        return

    book_id, issue_date = row
    issued_on = datetime.strptime(issue_date, "%Y-%m-%d").date()
    days_kept = (date.today() - issued_on).days
    late_days = max(0, days_kept - LOAN_DAYS)
    fine = late_days * FINE_PER_DAY

    cur.execute("UPDATE issues SET return_date = ?, fine = ? WHERE issue_id = ?",
                (date.today().isoformat(), fine, issue_id))
    cur.execute("UPDATE books SET copies = copies + 1 WHERE book_id = ?",
                (book_id,))
    conn.commit()

    print("Book returned.")
    if fine > 0:
        print(f"Late by {late_days} day(s). Fine = Rs.{fine}")
    else:
        print("Returned on time. No fine.")


# ---------- REPORTS ----------
def view_issued():
    cur.execute("""SELECT i.issue_id, b.title, s.name, i.issue_date
                   FROM issues i
                   JOIN books b ON i.book_id = b.book_id
                   JOIN students s ON i.student_id = s.student_id
                   WHERE i.return_date IS NULL""")
    rows = cur.fetchall()
    if not rows:
        print("No books are currently issued.")
        return
    print(f"\n{'IssueID':<9}{'Book':<28}{'Student':<20}{'Issued on':<12}")
    print("-" * 69)
    for r in rows:
        print(f"{r[0]:<9}{r[1]:<28}{r[2]:<20}{r[3]:<12}")


def view_overdue():
    cur.execute("""SELECT i.issue_id, b.title, s.name, i.issue_date
                   FROM issues i
                   JOIN books b ON i.book_id = b.book_id
                   JOIN students s ON i.student_id = s.student_id
                   WHERE i.return_date IS NULL""")
    found = False
    for issue_id, title, name, issue_date in cur.fetchall():
        issued_on = datetime.strptime(issue_date, "%Y-%m-%d").date()
        late_days = (date.today() - issued_on).days - LOAN_DAYS
        if late_days > 0:
            found = True
            print(f"Issue {issue_id}: '{title}' with {name} is "
                  f"{late_days} day(s) overdue. Fine so far: "
                  f"Rs.{late_days * FINE_PER_DAY}")
    if not found:
        print("No overdue books.")


# ---------- MENU ----------
def menu():
    print("""
===== LIBRARY MANAGEMENT SYSTEM =====
1. Add Book
2. View Books
3. Search Books
4. Register Student
5. View Students
6. Issue Book
7. Return Book
8. View Issued Books
9. View Overdue Books
0. Exit
""")


def main():
    create_tables()
    actions = {
        1: add_book,
        2: view_books,
        3: search_books,
        4: add_student,
        5: view_students,
        6: issue_book,
        7: return_book,
        8: view_issued,
        9: view_overdue,
    }
    while True:
        menu()
        choice = get_int("Enter your choice: ")
        if choice == 0:
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid choice. Try again.")
    conn.close()


if __name__ == "__main__":
    main()
    import sqlite3

conn = sqlite3.connect("library.db")
cur = conn.cursor()

# 1. All books
cur.execute("SELECT * FROM books")
print(cur.fetchall())

# 2. Which student has which book (JOIN)
cur.execute("""SELECT s.name, b.title, i.issue_date
               FROM issues i
               JOIN students s ON i.student_id = s.student_id
               JOIN books b ON i.book_id = b.book_id""")
print(cur.fetchall())

# 3. Number of books per author
cur.execute("SELECT author, COUNT(*) FROM books GROUP BY author")
print(cur.fetchall())