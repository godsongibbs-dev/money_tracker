from django import forms
from .models import Income
from category.models import Category

class IncomeForm(forms.ModelForm):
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
    source = forms.CharField(
        required=False,
        label="Source",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter income source (optional)'})
    )
    payment_method = forms.ChoiceField(
        choices=Income.PAYMENT_METHODS,
        label="Payment Method",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    date = forms.DateField(
        label="Date",
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    description = forms.CharField(
        required=False,
        label="Description",
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Optional description...'})
    )

    class Meta:
        model = Income
        fields = ['amount', 'category', 'source', 'payment_method', 'date', 'description']