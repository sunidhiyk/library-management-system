# tests/test_library.py
import os
import sys
import sqlite3
import pytest
from datetime import date

# Ensure Python can find src/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.services.library import Library
from src.models.book import Book
from src.models.member import Member

TEST_DB_PATH = "data/test_library.db"
os.environ["LIBRARY_DB_PATH"] = TEST_DB_PATH



@pytest.fixture(scope="module", autouse=True)
def setup_database():
    """Create a fresh test database before tests run."""
    os.makedirs("data", exist_ok=True)
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)

    conn = sqlite3.connect(TEST_DB_PATH)
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        author TEXT,
        isbn TEXT,
        copies_total INTEGER,
        copies_available INTEGER
    );
    CREATE TABLE members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        phone TEXT,
        max_books_allowed INTEGER
    );
    CREATE TABLE transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER,
        member_id INTEGER,
        issue_date TEXT,
        due_date TEXT,
        return_date TEXT,
        fine REAL
    );
    """)
    conn.commit()
    conn.close()
    yield
    try:
        os.remove(TEST_DB_PATH)
    except FileNotFoundError:
        pass


def test_add_book(monkeypatch):
    """Test that adding a book inserts data into the books table."""
    lib = Library()
    book = Book(title="The Alchemist", author="Paulo Coelho", isbn="111", copies_total=2)
    lib.add_book(book)

    # Verify using SQLite
    conn = sqlite3.connect(TEST_DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT title, author, copies_total, copies_available FROM books WHERE isbn='111'")
    row = cur.fetchone()
    conn.close()

    assert row == ("The Alchemist", "Paulo Coelho", 2, 2)


def test_register_member():
    """Test that registering a member inserts data into members table."""
    lib = Library()
    member = Member(name="Sunidhi", email="sunidhi@gmail.com", phone="9999999999")
    lib.register_member(member)

    conn = sqlite3.connect(TEST_DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name, email FROM members WHERE email='sunidhi@gmail.com'")
    row = cur.fetchone()
    conn.close()

    assert row == ("Sunidhi", "sunidhi@gmail.com")


def test_issue_book():
    """Test that issuing a book creates a transaction and updates copies."""
    lib = Library()

    # Create book and member in the same DB the Library uses
    conn = sqlite3.connect(os.environ["LIBRARY_DB_PATH"])
    cur = conn.cursor()
    cur.execute("DELETE FROM books;")
    cur.execute("DELETE FROM members;")
    cur.execute("DELETE FROM transactions;")
    conn.commit()

    cur.execute("""
        INSERT INTO books (id, title, author, isbn, copies_total, copies_available)
        VALUES (1, 'Book A', 'Author X', '123', 2, 2)
    """)
    cur.execute("""
        INSERT INTO members (id, name, email, phone, max_books_allowed)
        VALUES (1, 'Member A', 'a@b.com', '000', 3)
    """)
    conn.commit()
    conn.close()

    # Issue the book
    lib.issue_book(1, 1)

    # Verify transaction
    conn = sqlite3.connect(os.environ["LIBRARY_DB_PATH"])
    cur = conn.cursor()
    cur.execute("SELECT book_id, member_id FROM transactions WHERE book_id=1 AND member_id=1")
    tx = cur.fetchone()
    cur.execute("SELECT copies_available FROM books WHERE id=1")
    copies = cur.fetchone()[0]
    conn.close()

    assert tx == (1, 1)
    assert copies == 1



def test_return_book():
    """Test that returning a book updates availability and sets return_date."""
    lib = Library()
    conn = sqlite3.connect(os.environ["LIBRARY_DB_PATH"])
    cur = conn.cursor()

    # Ensure a transaction exists
    cur.execute("SELECT id FROM transactions WHERE return_date IS NULL LIMIT 1")
    tx = cur.fetchone()
    if not tx:
        cur.execute("""
            INSERT INTO transactions (book_id, member_id, issue_date, due_date)
            VALUES (1, 1, ?, ?)
        """, (date.today().isoformat(), date.today().isoformat()))
        conn.commit()
        cur.execute("SELECT id FROM transactions WHERE return_date IS NULL LIMIT 1")
        tx = cur.fetchone()

    tx_id = tx[0]
    lib.return_book(tx_id)

    cur.execute("SELECT return_date FROM transactions WHERE id=?", (tx_id,))
    returned = cur.fetchone()[0]
    cur.execute("SELECT copies_available FROM books WHERE id=1")
    copies = cur.fetchone()[0]
    conn.close()

    assert returned is not None
    assert copies >= 1

