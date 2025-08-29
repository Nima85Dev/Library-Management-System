from django.contrib import admin
from .models import Author, Category, Book, BookCopy, Borrower, Loan
# Register your models here.

admin.site.register(Author)
admin.site.register(Category)
admin.site.register(Book)
admin.site.register(BookCopy)
admin.site.register(Borrower)
admin.site.register(Loan)
