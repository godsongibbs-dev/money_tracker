from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.db import IntegrityError
from django.contrib.auth.decorators import login_required, user_passes_test, permission_required
from django.contrib.auth.forms import PasswordChangeForm
from django.db.models import Sum
from django.utils import timezone
from datetime import datetime
from django.db import models
from .models import CustomUser # your custom user model
from transaction.models import Transaction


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
            return redirect('dashboard')
        else:
            return redirect('users:user_dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone').strip()
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        profile_image = request.FILES.get('profile_image')
        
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
            
            # Save Profile info
            user.profile.full_name = full_name
            user.profile.phone = phone
            if profile_image:
                user.profile.profile_picture = profile_image
            user.profile.save()
            
            messages.success(request, "Registration successful. You can now log in.")
            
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
            return redirect('dashboard')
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
                return redirect('dashboard')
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
# @login_required
# @permission_required('users:admin_dashboard', raise_exception=True)
@login_required
def user_dashboard(request):
    user = request.user
    
    # Redirect admins to admin dashboard
    if user.is_staff or user.is_superuser:
        return redirect('dashboard') # Return to admin dashboard

    # Fetch only this user's transactions
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')[:10] # get latest 10 transactions

    # Calculate total income and expenses
    total_income = transactions.filter(transaction_type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(transaction_type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_expense
    
    # Monthly Calculations
    current_month = timezone.now().month
    current_year = timezone.now().year
    
    # Monthly filter (note the double underscores)
    monthly_transactions = transactions.filter(date__month=current_month, date__year=current_year)

    # Monthly totals
    monthly_income = monthly_transactions.filter(transaction_type='income').aggregate(total=models.Sum('amount'))['total'] or 0
    monthly_expense = monthly_transactions.filter(transaction_type='expense').aggregate(total=models.Sum('amount'))['total'] or 0
    monthly_saving = monthly_income - monthly_expense
    
    
    
    # Pass everything to template
    context = {
        'transactions': transactions,
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'monthly_income': monthly_income,
        'monthly_expense': monthly_expense,
        'monthly_saving': monthly_saving,
    }

    return render(request, 'users/user_dashboard.html', context)

@login_required
def admin_dashboard(request):
    # Dashboard for admin users - check admin role
    if not is_admin(request.user):
        messages.error(request, "You don't have permission to access the admin dashboard.")
        return redirect('users:user_dashboard')
    
    users = CustomUser.objects.filter(role='user')
    admin_count = CustomUser.objects.filter(role='admin').count()
    total_users = CustomUser.objects.count()
    
    context = {
        'users': users,
        'admin_count': admin_count,
        'total_users': total_users,
    }
    return render(request, 'users/admin_dashboard.html',context)

@login_required
def view_user_dashboard(request,user_id):
    # Admin view of user dashboard
    if not is_admin(request.user):
        messages.error(request, "Access denied.")
        return redirect('users:user_dashboard')
    
    user = get_object_or_404(CustomUser, id=user_id, role='user')
    return render(request, 'users/view_user_dashboard.html', {'viewing_user': user})

# --- Profile View---
def profile_view(request):
    return render(request, 'users/profile.html', {'user': request.user})

# --- Profile Edit ---
def profile_edit(request):
    user = request.user
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        
        # Validate Username uniqueness (excluding current user)
        if username and username != user.username:
            if CustomUser.objects.filter(username=username).exclude(id=user.id).exists():
                messages.error(request, "Username already taken.")
                return render(request, 'users/profile_edit.html', {'user': user})
            user.username = username
            
        # Validate email uniqueness (exclude current user)
        if email and email != user.email:
            if CustomUser.objects.filter(email=email).exclude(id=user.id).exists():
                messages.error(request, "Email already in use.")
                return render(request, 'users/profile_edit.html', {'user', user})
            user.email = email
            
        user.save()
        messages.success(request, "Profile update successfully.")
        return redirect('users:profile')
    
    return render(request, 'users/profile_edit.html', {'user': user})

# Only fetch transaction of the logged-in user
@login_required
def transaction_list(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    return render(request, 'users/user_transactions.html', {'transactions': transactions})