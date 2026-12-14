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