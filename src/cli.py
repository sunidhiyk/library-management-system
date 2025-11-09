# src/cli.py
from src.models.book import Book
from src.models.member import Member
from src.services.library import Library

lib = Library()

def main():
    while True:
        print("\n📚 LIBRARY MANAGEMENT SYSTEM")
        print("1. Add Book")
        print("2. Register Member")
        print("3. Issue Book")
        print("4. Return Book")
        print("5. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            title = input("Title: ")
            author = input("Author: ")
            isbn = input("ISBN: ")
            copies = int(input("Total copies: "))
            book = Book(title=title, author=author, isbn=isbn, copies_total=copies, copies_available=copies)
            lib.add_book(book)

        elif choice == "2":
            name = input("Name: ")
            email = input("Email: ")
            phone = input("Phone: ")
            member = Member(name=name, email=email, phone=phone)
            lib.register_member(member)

        elif choice == "3":
            book_id = int(input("Book ID: "))
            member_id = int(input("Member ID: "))
            lib.issue_book(book_id, member_id)

        elif choice == "4":
            tx_id = int(input("Transaction ID: "))
            lib.return_book(tx_id)

        elif choice == "5":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Try again.")

if __name__ == "__main__":
    main()
