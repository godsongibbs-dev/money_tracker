from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()

# We use django forms for the helper of validate inputs
class CustomUserRegisterValidator:
    @staticmethod
    def validate(data):
        errors = {}
        if not data.get('username'):
            errors['username'] = 'Username is required'
        if not data.get('email'):
            errors['email'] = 'Email is required'
        if not data.get('password'):
            errors['password'] = 'Password is required'
        if data.get('password') != data.get('password'):
            errors['password2'] = 'Password do not match'
        if User.objects.filter(username=data.get('username')).exists():
            errors['username'] = 'Username already taken'
        if User.objects.filter(email=data.get('email')).exists():
            errors['email'] = 'Email already registered'
        return errors