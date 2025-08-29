 Library Management System


 1. Project Overview

        The Library Management System is a Django-based web application designed to manage library resources efficiently.  
        It allows librarians to handle books, authors, categories, and borrowers, while providing users the ability to register, log in, browse books, borrow and return copies, and track their active and past loans.  

        The project also includes an Admin Dashboard for staff to monitor library statistics, overdue loans, and most borrowed books.

 2. Features

        Authentication & Accounts

            - User registration and login system.
            - Password reset functionality.
            - Automatic borrower profile creation on signup.
            - Role-based access (Users vs. Staff/Admin).

        Book & Author Management

            - Add, update, and delete books, authors, and categories (staff only).
            - Upload book cover images and author photos.
            - Track copies of each book with different statuses (available, on loan, reserved, maintenance).

        Borrowing System

            - Users can borrow available copies.
            - Automatic loan due date (default 14 days).
            - Users can view active and returned loans.
            - Staff can return books on behalf of users.
            - Prevents multiple active loans of the same copy.

        Admin Dashboard

            - Total books, copies, and borrowers overview.
            - Number of available vs. borrowed books.
            - List of overdue loans.
            - Top borrowed books.

        Other Features
        
            - Category-based book browsing.
            - Staff-only manual loan creation.
            - Media and static file support.


 3. Technologies Used

    - Backend Framework: Django 5.2.4
    - Database: SQLite (default, easily switchable to PostgreSQL/MySQL)
    - Authentication: Django’s built-in auth system
    - Frontend: Django Templates, HTML, CSS
    - File Handling: Django Media Storage (for book covers & author photos)
    - Admin Panel: Django Admin (customized for library models)

4. Installation Instructions
    
    Install all the dependencies in the Requirements.txt (pip install -r requirements.txt)