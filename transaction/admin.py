from django.contrib import admin
from .models import Transaction, Category

# Register your models here.
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('title', 'amount', 'category', 'transaction_type', 'description', 'date')
    list_filter = ('title', 'transaction_type', 'category', 'date')
    search_fields = ('title', 'category__name', 'description')
