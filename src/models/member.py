# src/models/member.py

class Member:
    def __init__(self, id=None, name="", email="", phone="", max_books_allowed=3):
        self.id = id
        self.name = name
        self.email = email
        self.phone = phone
        self.max_books_allowed = max_books_allowed

    def __str__(self):
        return f"{self.name} (Email: {self.email}, Max Books: {self.max_books_allowed})"
