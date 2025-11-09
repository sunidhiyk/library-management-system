# src/models/transaction.py
import datetime

class Transaction:
    def __init__(self, id=None, book_id=None, member_id=None,
                 issue_date=None, due_date=None, return_date=None, fine=0.0):
        self.id = id
        self.book_id = book_id
        self.member_id = member_id
        self.issue_date = issue_date or datetime.date.today().isoformat()
        self.due_date = due_date or (datetime.date.today() + datetime.timedelta(days=14)).isoformat()
        self.return_date = return_date
        self.fine = fine

    def __str__(self):
        return f"BookID: {self.book_id}, MemberID: {self.member_id}, Issued: {self.issue_date}, Due: {self.due_date}"
