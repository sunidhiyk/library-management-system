# src/exceptions.py

class BookNotFoundError(Exception):
    pass

class MemberNotFoundError(Exception):
    pass

class BookUnavailableError(Exception):
    pass

class BorrowLimitExceededError(Exception):
    pass
