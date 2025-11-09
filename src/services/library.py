# src/services/library.py
from src.db import get_db_connection
from src.models.book import Book
from src.models.member import Member
from src.models.transaction import Transaction
import datetime

class Library:
    # Add a book
    def add_book(self, book: Book):
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO books (title, author, isbn, copies_total, copies_available)
                VALUES (?, ?, ?, ?, ?)
            """, (book.title, book.author, book.isbn, book.copies_total, book.copies_available))
            print(f"✅ Book added: {book.title}")

    # Register a member
    def register_member(self, member: Member):
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO members (name, email, phone, max_books_allowed)
                VALUES (?, ?, ?, ?)
            """, (member.name, member.email, member.phone, member.max_books_allowed))
            print(f"✅ Member registered: {member.name}")

    # Issue a book
    def issue_book(self, book_id, member_id):
        with get_db_connection() as conn:
            cur = conn.cursor()

            # check book availability
            cur.execute("SELECT copies_available FROM books WHERE id=?", (book_id,))
            row = cur.fetchone()
            if not row or row["copies_available"] <= 0:
                raise Exception("Book not available.")

            # check member borrowed count
            cur.execute("SELECT COUNT(*) AS cnt FROM transactions WHERE member_id=? AND return_date IS NULL", (member_id,))
            borrowed = cur.fetchone()["cnt"]

            cur.execute("SELECT max_books_allowed FROM members WHERE id=?", (member_id,))
            allowed = cur.fetchone()["max_books_allowed"]

            if borrowed >= allowed:
                raise Exception("Member has reached max borrowing limit.")

            # issue book
            cur.execute("UPDATE books SET copies_available = copies_available - 1 WHERE id=?", (book_id,))
            issue_date = datetime.date.today().isoformat()
            due_date = (datetime.date.today() + datetime.timedelta(days=14)).isoformat()
            cur.execute("""
                INSERT INTO transactions (book_id, member_id, issue_date, due_date)
                VALUES (?, ?, ?, ?)
            """, (book_id, member_id, issue_date, due_date))
            print(f"📘 Book {book_id} issued to Member {member_id}")

    # Return a book
    def return_book(self, transaction_id):
        with get_db_connection() as conn:
            cur = conn.cursor()

            cur.execute("SELECT book_id, due_date FROM transactions WHERE id=? AND return_date IS NULL", (transaction_id,))
            tx = cur.fetchone()
            if not tx:
                raise Exception("Transaction not found or already returned.")

            book_id = tx["book_id"]
            due_date = datetime.date.fromisoformat(tx["due_date"])
            today = datetime.date.today()

            fine = 0
            if today > due_date:
                fine = (today - due_date).days * 2  # ₹2 per day fine

            cur.execute("UPDATE transactions SET return_date=?, fine=? WHERE id=?",
                        (today.isoformat(), fine, transaction_id))
            cur.execute("UPDATE books SET copies_available = copies_available + 1 WHERE id=?", (book_id,))
            print(f"✅ Book {book_id} returned. Fine: ₹{fine}")
