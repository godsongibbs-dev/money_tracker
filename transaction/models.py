from django.db import models
from category.models import Category
from django.contrib.auth.models import User
from django.conf import settings

# Create your models here.
class Transaction(models.Model):
    TRANSACTION_TYPE = (
        ('income', 'Income'),
        ('expense', 'Expense'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200, default="No Title")
    category = models.ForeignKey('category.Category', on_delete=models.SET_NULL, null=True, blank=True)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    date = models.DateField(auto_now_add=True)
    # is_deleted = models.BooleanField(default=False)
    # delete_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} - ({self.transaction_type})"