from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.utils.timezone import now
from django.urls import reverse_lazy
from django.db.models import Count, Q
from django.contrib import messages

from .models import Book, Author, Category, BookCopy, Borrower, Loan
from .forms import LoanForm, BookCopyForm

# -----------------------------
# Book Views
# -----------------------------

class BookListView(ListView):
    model = Book
    template_name = 'lib/book_list.html'
    context_object_name = 'books'

    def get_queryset(self):
        return Book.objects.annotate(
            total_copies=Count('copies'),
            available_copies=Count('copies', filter=Q(copies__status='available'))
        ).prefetch_related('authors', 'categories')


class BookDetailView(DetailView):
    model = Book
    template_name = 'lib/book_detail.html'
    context_object_name = 'book'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['available_copies'] = self.object.copies.filter(status='available')
        return context


@method_decorator(staff_member_required, name='dispatch')
class BookCreateView(CreateView):
    model = Book
    fields = ['title', 'authors', 'categories', 'isbn', 'description', 'published_year', 'photo']
    template_name = 'lib/book_form.html'
    success_url = reverse_lazy('book_list')


@method_decorator(staff_member_required, name='dispatch')
class BookUpdateView(UpdateView):
    model = Book
    fields = ['title', 'authors', 'categories', 'isbn', 'description', 'published_year', 'photo']
    template_name = 'lib/book_form.html'
    success_url = reverse_lazy('book_list')


@method_decorator(staff_member_required, name='dispatch')
class BookDeleteView(DeleteView):
    model = Book
    template_name = 'lib/book_confirm_delete.html'
    success_url = reverse_lazy('book_list')


# -----------------------------
# Author Views
# -----------------------------

class AuthorListView(ListView):
    model = Author
    template_name = 'lib/author_list.html'
    context_object_name = 'authors'


class AuthorDetailView(DetailView):
    model = Author
    template_name = 'lib/author_detail.html'
    context_object_name = 'author'


@method_decorator(staff_member_required, name='dispatch')
class AuthorCreateView(CreateView):
    model = Author
    fields = ['name', 'birth_date', 'biography', 'photo']
    template_name = 'lib/author_form.html'
    success_url = reverse_lazy('author_list')


@method_decorator(staff_member_required, name='dispatch')
class AuthorUpdateView(UpdateView):
    model = Author
    fields = ['name', 'birth_date', 'biography', 'photo']
    template_name = 'lib/author_form.html'
    success_url = reverse_lazy('author_list')


@method_decorator(staff_member_required, name='dispatch')
class AuthorDeleteView(DeleteView):
    model = Author
    template_name = 'lib/author_confirm_delete.html'
    success_url = reverse_lazy('author_list')


# -----------------------------
# Category Views
# -----------------------------

class CategoryListView(ListView):
    model = Category
    template_name = 'lib/category_list.html'
    context_object_name = 'categories'


@method_decorator(staff_member_required, name='dispatch')
class CategoryCreateView(CreateView):
    model = Category
    fields = ['name']
    template_name = 'lib/category_form.html'
    success_url = reverse_lazy('category_list')


@method_decorator(staff_member_required, name='dispatch')
class CategoryUpdateView(UpdateView):
    model = Category
    fields = ['name']
    template_name = 'lib/category_form.html'
    success_url = reverse_lazy('category_list')


@method_decorator(staff_member_required, name='dispatch')
class CategoryDeleteView(DeleteView):
    model = Category
    template_name = 'lib/category_confirm_delete.html'
    success_url = reverse_lazy('category_list')


# -----------------------------
# Borrow a Book Copy
# -----------------------------

@login_required
def borrow_book(request, copy_id):
    if request.user.is_staff:
        messages.error(request, "Staff members cannot borrow books.")
        return redirect('book_list')

    copy = get_object_or_404(BookCopy, id=copy_id)

    if copy.status != 'available':
        messages.warning(request, "This book copy is not available.")
        return redirect('book_detail', pk=copy.book.id)

    borrower, created = Borrower.objects.get_or_create(user=request.user)

    if Loan.objects.filter(book_copy=copy, borrower=borrower, return_date__isnull=True).exists():
        messages.info(request, "You've already borrowed this book copy.")
        return redirect('my_loans')

    Loan.objects.create(
        borrower=borrower,
        book_copy=copy,
        due_date=timezone.now().date() + timezone.timedelta(days=14)
    )

    copy.status = 'on_loan'
    copy.save()

    messages.success(request, f"You have successfully borrowed '{copy.book.title}'.")
    return redirect('my_loans')


# -----------------------------
# Return Book Copy (Staff only)
# -----------------------------

@staff_member_required
def return_book(request, loan_id):
    if request.method != 'POST':
        messages.error(request, "Invalid request method.")
        return redirect('overdue_loans')

    loan = get_object_or_404(Loan, id=loan_id, return_date__isnull=True)

    loan.return_date = timezone.now().date()
    loan.book_copy.status = 'available'
    loan.book_copy.save()
    loan.save()

    messages.success(request, f"You have returned '{loan.book_copy.book.title}'.")
    return redirect('overdue_loans')


# -----------------------------
# My Loans View
# -----------------------------

@login_required
def my_loans(request):
    borrower, _ = Borrower.objects.get_or_create(user=request.user)

    active_loans = Loan.objects.filter(
        borrower=borrower,
        return_date__isnull=True
    ).select_related('book_copy__book')

    returned_loans = Loan.objects.filter(
        borrower=borrower,
        return_date__isnull=False
    ).select_related('book_copy__book')

    context = {
        'active_loans': active_loans,
        'returned_loans': returned_loans
    }
    return render(request, 'lib/my_loans.html', context)


# -----------------------------
# Overdue Loans View (Admin only)
# -----------------------------

@staff_member_required
def overdue_loans(request):
    today = timezone.now().date()
    loans = Loan.objects.filter(
        return_date__isnull=True,
        due_date__lt=today
    ).select_related('borrower__user', 'book_copy__book')

    context = {
        'loans': loans,
        'today': today
    }
    return render(request, 'lib/overdue_loans.html', context)


# -----------------------------
# Manual Loan Create (Admin only)
# -----------------------------

@staff_member_required
def create_manual_loan(request):
    if request.method == 'POST':
        form = LoanForm(request.POST)
        if form.is_valid():
            loan = form.save()
            loan.book_copy.status = 'on_loan'
            loan.book_copy.save()
            messages.success(request, "Loan created successfully.")
            return redirect('overdue_loans')
    else:
        form = LoanForm()
    return render(request, 'lib/manual_loan_form.html', {'form': form})


# -----------------------------
# BookCopy and Borrower Views (Admin only)
# -----------------------------

@method_decorator(staff_member_required, name='dispatch')
class BookCopyListView(ListView):
    model = BookCopy
    template_name = 'lib/bookcopy_list.html'
    context_object_name = 'bookcopies'

@method_decorator(staff_member_required, name='dispatch')
class BookCopyDetailView(DetailView):
    model = BookCopy
    template_name = 'lib/bookcopy_detail.html'

@method_decorator(staff_member_required, name='dispatch')
class BookCopyCreateView(CreateView):
    model = BookCopy
    form_class = BookCopyForm
    template_name = 'lib/bookcopy_form.html'
    success_url = reverse_lazy('bookcopy_list')

@method_decorator(staff_member_required, name='dispatch')
class BookCopyUpdateView(UpdateView):
    model = BookCopy
    form_class = BookCopyForm
    template_name = 'lib/bookcopy_form.html'
    success_url = reverse_lazy('bookcopy_list')

@method_decorator(staff_member_required, name='dispatch')
class BookCopyDeleteView(DeleteView):
    model = BookCopy
    template_name = 'lib/bookcopy_confirm_delete.html'
    success_url = reverse_lazy('bookcopy_list')

@method_decorator(staff_member_required, name='dispatch')
class BorrowerListView(ListView):
    model = Borrower
    template_name = 'lib/borrower_list.html'
    context_object_name = 'borrowers'

@method_decorator(staff_member_required, name='dispatch')
class BorrowerDetailView(DetailView):
    model = Borrower
    template_name = 'lib/borrower_detail.html'

@method_decorator(staff_member_required, name='dispatch')
class BorrowerUpdateView(UpdateView):
    model = Borrower
    fields = ['membership_start', 'active']
    template_name = 'lib/borrower_form.html'
    success_url = reverse_lazy('borrower_list')


@staff_member_required
def admin_dashboard(request):
    today = now().date()

    context = {
        'total_books': Book.objects.count(),
        'total_copies': BookCopy.objects.count(),
        'available_copies': BookCopy.objects.filter(status='available').count(),
        'total_borrowers': Borrower.objects.count(),
        'overdue_loans': Loan.objects.filter(return_date__isnull=True, due_date__lt=today),
        'top_books': Book.objects.annotate(loan_count=Count('copies__loan')).order_by('-loan_count')[:5],
    }

    return render(request, 'lib/admin_dashboard.html', context)
