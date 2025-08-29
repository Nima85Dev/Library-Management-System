from django.urls import path
from . import views

urlpatterns = [
    # Book URLs
    path('', views.BookListView.as_view(), name='book_list'),
    path('book/<int:pk>/', views.BookDetailView.as_view(), name='book_detail'),
    path('book/create/', views.BookCreateView.as_view(), name='book_create'),
    path('book/<int:pk>/update/', views.BookUpdateView.as_view(), name='book_update'),
    path('book/<int:pk>/delete/', views.BookDeleteView.as_view(), name='book_delete'),

    # Author URLs
    path('authors/', views.AuthorListView.as_view(), name='author_list'),
    path('author/<int:pk>/', views.AuthorDetailView.as_view(), name='author_detail'),
    path('author/create/', views.AuthorCreateView.as_view(), name='author_create'),
    path('author/<int:pk>/update/', views.AuthorUpdateView.as_view(), name='author_update'),
    path('author/<int:pk>/delete/', views.AuthorDeleteView.as_view(), name='author_delete'),

    # Category URLs
    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('category/create/', views.CategoryCreateView.as_view(), name='category_create'),
    path('category/<int:pk>/update/', views.CategoryUpdateView.as_view(), name='category_update'),
    path('category/<int:pk>/delete/', views.CategoryDeleteView.as_view(), name='category_delete'),

    # Loan URLs
    path('loans/my/', views.my_loans, name='my_loans'),
    path('loans/borrow/<int:copy_id>/', views.borrow_book, name='borrow_book'),
    path('loans/return/<int:loan_id>/', views.return_book, name='return_book'),
    path('loans/overdue/', views.overdue_loans, name='overdue_loans'),
    path('loans/manual/', views.create_manual_loan, name='manual_loan_create'),

    # BookCopy URLs
    path('bookcopies/', views.BookCopyListView.as_view(), name='bookcopy_list'),
    path('bookcopies/<int:pk>/', views.BookCopyDetailView.as_view(), name='bookcopy_detail'),
    path('bookcopies/create/', views.BookCopyCreateView.as_view(), name='bookcopy_create'),
    path('bookcopies/<int:pk>/update/', views.BookCopyUpdateView.as_view(), name='bookcopy_update'),
    path('bookcopies/<int:pk>/delete/', views.BookCopyDeleteView.as_view(), name='bookcopy_delete'),

    # Borrower URLs
    path('borrowers/', views.BorrowerListView.as_view(), name='borrower_list'),
    path('borrowers/<int:pk>/', views.BorrowerDetailView.as_view(), name='borrower_detail'),
    path('borrowers/<int:pk>/update/', views.BorrowerUpdateView.as_view(), name='borrower_update'),

    # Admin Dashboard URL
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),

]
