from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Q
# --------------------
class Author(models.Model):
    name = models.CharField(max_length=100)
    birth_date = models.DateField(null=True, blank=True)
    biography = models.TextField(blank=True)
    photo = models.ImageField(upload_to= 'AuthorPhotos/', blank= True, null= True)

    def __str__(self):
        return self.name

# --------------------
class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

# --------------------
class Book(models.Model):
    title = models.CharField(max_length=200)
    authors = models.ManyToManyField(Author)
    categories = models.ManyToManyField(Category, blank=True)
    isbn = models.CharField(max_length=13, unique=True)
    description = models.TextField(blank=True)
    published_year = models.PositiveIntegerField()
    photo = models.ImageField(upload_to='BookPhotos/', null=True, blank= True)

    def __str__(self):
        return self.title

# --------------------
class BookCopy(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('on_loan', 'On Loan'),
        ('reserved', 'Reserved'),
        ('maintenance', 'Maintenance'),
    ]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='copies')
    copy_number = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')

    class Meta:
        unique_together = ('book', 'copy_number')

    def __str__(self):
        return f"{self.book.title} - Copy {self.copy_number}"

# --------------------
class Borrower(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    membership_start = models.DateField(default=timezone.now)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


# --------------------
class Loan(models.Model):
    borrower = models.ForeignKey(Borrower, on_delete=models.CASCADE)
    book_copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT)
    loan_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['book_copy'],
                condition=Q(return_date__isnull=True),
                name='unique_active_loan_per_book_copy'
            )
        ]

    def is_overdue(self):
        return not self.return_date and timezone.now().date() > self.due_date

    def __str__(self):
        return f"{self.borrower} borrowed {self.book_copy}"
