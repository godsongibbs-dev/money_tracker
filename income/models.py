from django.db import models
from django.conf import settings

# Create your models here.
class Income(models.Model):
    PAYMENT_METHODS = (
        ('cash', 'Cash'),
        ('mobile', 'Mobile Money'),
        ('bank', 'Bank Transfer'),
    )
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey('category.Category', on_delete=models.SET_NULL, null=True)
    source = models.CharField(max_length=255, blank=True, null=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='cash')
    date = models.DateField()
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    
    def __str__(self):
        return f"{self.amount} - {self.category} - {self.user.username}"