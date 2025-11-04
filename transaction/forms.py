from django import forms
from .models import Transaction
from category.models import Category

class TransactionForm(forms.ModelForm):
    title = forms.CharField(
        label="Transaction Title",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter transaction title'
        })
    )
    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Amount",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter amount'})
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        label="Category",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    transaction_type = forms.ChoiceField(
        choices=Transaction.TRANSACTION_TYPE,
        label="Type",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
  
    description = forms.CharField(
        required=False,
        label="Description",
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Optional description...'})
    )

    class Meta:
        model = Transaction
        # Hapa tunajumuisha category, transaction_type na description
        fields = ['title', 'amount', 'category', 'transaction_type', 'description']