from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from users.models import CustomUser, Profile


# Create your views here
def home(request):
    return render(request, 'home.html')

# def dashboard(request):
    
#     # Redirect admins to admin dashboard
#     if not is_admin:
#         messages.error(request, "You don't have permission to access the admin dashboard.")
#         return redirect('users:user_dashboard')

#     all_users = CustomUser.objects.all()
#     context ={
#         'all_users': all_users,
#         'profiles': profiles,
#     }
#     return render(request, 'dashboard.html', context)
#     # return render(request, 'dashboard.html')    
    
@login_required
def dashboard(request):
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
    # Dashboard for admin users - check admin role
    if not is_admin(request.user):
        messages.error(request, "You don't have permission to access the admin dashboard.")
        return redirect('users:user_dashboard')
    
    users = CustomUser.objects.filter(role='user')
    admin_count = CustomUser.objects.filter(role='admin').count()
    total_users = CustomUser.objects.count()
    profiles = Profile.objects.filter().order_by('created_at')
    
    
    context = {
        'users': users,
        'admin_count': admin_count,
        'total_users': total_users,
        'profiles': profiles,
    }
    return render(request, 'dashboard.html' ,context)