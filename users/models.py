from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings

# from django.contrib.auth.models import User

# Create your models here.
class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    ROLE_CHOICE = (
        ('admin', 'Admin'),
        ('user', 'User')
    )
    role = models.CharField(max_length=10,choices=ROLE_CHOICE,default='user')
    def save(self, *args, **kwargs):
            # Automatically give admin role access to Django admin site
        if self.role == 'admin':
            self.is_staff = True
            self.is_superuser = True
        elif self.role == 'user':
            # Don't automatically remove staff status if it was manually set
            # Only remove if it's specifically a user role
            self.is_staff = False
            self.is_superuser = False
        super().save(*args, **kwargs)
        
    def  __str__(self):
        return f"{self.username} ({self.role})"


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=150 ,blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    profile_image = models.ImageField(upload_to='profile_images/', default='profile_images/default.jpg', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"

# FiXED: Signal signal receiver to avoid duplication
@receiver(post_save, sender=CustomUser)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    # Create or update the user profile when CustomUser is saved
    if created:
        Profile.objects.create(user=instance)
    else:
        # Safely get or create profile and update
        profile, created = Profile.objects.get_or_create(user=instance)
        if not created:
            # if profile already exists, save it to trigger any updates
            profile.save()