# src/models/book.py

class Book:
    def __init__(self, id=None, title="", author="", isbn="", copies_total=1, copies_available=1):
        self.id = id
        self.title = title
        self.author = author
        self.isbn = isbn
        self.copies_total = copies_total
        self.copies_available = copies_available

    def borrow(self):
        if self.copies_available <= 0:
            raise ValueError("No copies available.")
        self.copies_available -= 1

    def return_copy(self):
        if self.copies_available < self.copies_total:
            self.copies_available += 1

    def __str__(self):
        return f"{self.title} by {self.author} (Available: {self.copies_available}/{self.copies_total})"
