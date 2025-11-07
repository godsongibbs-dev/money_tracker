from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.db import IntegrityError
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import PasswordChangeForm
from .models import CustomUser # your custom user model


# --- Helper Functions ---
def is_admin(user):
    # Check if user is ADMIN
    return user.is_authenticated and user.role == 'admin'

def is_user(user):
    # Check if user is normal USER
    return user.is_authenticated and user.role == 'user'

def is_admin_or_staff(user):
    # More flexible admin check
    return user.is_authenticated and (user.role == 'admin' or user.is_staff)


# --- Register ---
def register(request):
    # If use is already authenticated, redirect to appropriate dashboard
    if request.user.is_authenticated:
        if is_admin(request.user):
            return redirect('users:admin_dashboard')
        else:
            return redirect('users:user_dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
        errors = {}        
        
        if not username:
            errors['username'] = "Username is required."
        elif CustomUser.objects.filter(username=username).exists():
            errors['username'] = "Username already in use."
            
        if not email:
                errors['email'] = "Email is required."
        elif CustomUser.objects.filter(email=email).exists():
            errors['email'] = "Email already in use."
            
        if not password:
            errors['password']= "Password is required."
        elif len(password) < 6:
            errors['password'] = "Password must be at least 6 characters."
            
        if password != password2:
            errors['password2'] = "Passwords do not match."
            
        if errors:
            return render(request, 'users/register.html', {'errors': errors})
        
        try:
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                role='user' # Default role for new registrations
            )
        except IntegrityError as e:
            messages.error(request, "Something went wrong. Please try again.")
            print(f"IntegrityError: {e}") # For debugging
            return render(request, 'users/register.html', {'errors': {'general': 'Registration failed'}})
    return render(request, 'users/register.html')

# --- Login ---
def login_view(request):
    # If user is already authenticated, redirect to appropriate dashboard
    if request.user.is_authenticated:
        if is_admin(request.user):
            return redirect('users:admin_dashboard')
        else:
            return redirect('users:user_dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            
            # Redirect based on role
            if user.role == 'admin':
                return redirect('users:admin_dashboard')
            else:
                return redirect('users:user_dashboard')
        else:
            messages.error(request, "Invalid username or password.")
            
    return render(request, 'users/login.html')

# ---- Logout ----
@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('users:login')

# --- Dashboards --
@login_required
def user_dashboard(request):
    # Dashboard for normal users - also handles role based access
    if is_admin(request.user):
        return redirect('users:admin_dashboard')
    return render(request, 'users/user_dashboard.html')

@login_required
def admin_dashboard(request):
    # Dashboard for admin users - check admin role
    if not is_admin(request.user):
        messages.error(request, "You don't have permission to access the admin dashboard.")
        return redirect('users:user_dashboard')