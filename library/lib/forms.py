from django import forms
from .models import Loan, BookCopy

class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ['borrower', 'book_copy', 'due_date']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show available book copies in dropdown
        self.fields['book_copy'].queryset = BookCopy.objects.filter(status='available')

    def clean(self):
        cleaned_data = super().clean()
        book_copy = cleaned_data.get('book_copy')

        if book_copy and book_copy.status != 'available':
            raise forms.ValidationError("This book copy is not available for loan.")

        return cleaned_data




class BookCopyForm(forms.ModelForm):
    class Meta:
        model = BookCopy
        fields = ['book', 'copy_number', 'status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'book': forms.Select(attrs={'class': 'form-control'}),
            'copy_number': forms.NumberInput(attrs={'class': 'form-control'}),
        }
