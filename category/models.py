from django.db import models
from django.conf import settings

# Create your models here.
class Category(models.Model):
    CATEGORY_TYPES = (
        ('income', 'Income'),
        ('expense', 'Expense'),
    )
    
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=10, choices=CATEGORY_TYPES, default='expense')
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, default=1)
    
    class Meta:
        unique_together = ('user', 'name') # Each user can only have one "Food", etc.
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.type})" 