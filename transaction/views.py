from django.shortcuts import render, redirect, get_object_or_404
from .models import Transaction
from category.models import Category
from .forms import TransactionForm
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from django.db import models
from django.contrib.auth.decorators import login_required, permission_required

# Create your views here.
# Add a Category
@login_required
def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        type_ = request.POST.get('type')
        
        # Validation
        if not name:
            messages.error(request, "Category name is required.")
            return redirect('transaction:category_list')
        
        Category.objects.create(
            name=name,
            type=type_,
            user=request.user
        )
        messages.success(request, f"Category '{name}' added successfully.")
        return redirect('transaction:category_list')
    
    return render(request, 'transaction/add_category.html')

# List Categories
@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    return render(request, 'transaction/category_list.html', {'categories': categories})

# Edit Category
@login_required
def edit_category(request, category_id):
    category = get_object_or_404(Category, id=category_id, user=request.user)
    if request.method == 'POST':
        name = request.POST.get('name')
        type_ = request.POST.get('type')
        
        # Validation
        if not name:
            messages.error(request, "Category name is required.")
            return redirect('transaction:category_list')
        
        category.name = name
        category.type = type_
        category.save()
        messages.success(request, f"Category '{name}' updated successfully.")
        return redirect('transaction:category_list')
    return render(request, 'transaction/edit_category.html', {'category': category})

# Delete Category
@login_required
def delete_category(request, category_id):
    category = get_object_or_404(Category, id=category_id, user=request.user)
    category.delete()
    messages.success(request, f"Category '{category.name}' deleted successfully.")
    return redirect('transaction:category_list')


# Create a Transaction List
@login_required
# Only fetch transaction of the logged-in user
def transaction_list(request):
    user = request.user
    
    # Redirect admins to admin dashboard
    if user.is_staff or user.is_superuser:
        return redirect('dashboard') # Return to admin dashboard
    
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')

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
    
    return render(request, 'transaction/transaction_list.html', context)
    


# Add transaction
@login_required
# @permission_required('transaction:add_transaction_list', raise_exception=True)
def add_transaction(request):
    # if not request.user.has_perm('transaction:add_transaction_list'):
        # return HttpResponseForbidden("You cannot view this page")
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False) # don't save yet
            transaction.user = request.user # assign logged-in user
            transaction.save()
            # form.save()
            messages.success(request, 'Your Transaction has been added successfully.')
            return redirect('transaction:transaction_list') # after save, redirect to list
        else:
            messages.error(request, 'Error adding transaction. Check the form.')
    else:
        form = TransactionForm()
    return render(request, 'transaction/add_transaction.html', {'form': form})

# Edit an existing transaction
@login_required
def edit_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user) # only own transaction
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated successfully!')
            return redirect('transaction:transaction_list')
    else:
        form = TransactionForm(instance=transaction)
    return render(request, 'transaction/edit_transaction.html', {'form': form})

# Delete a transaction
@login_required
def delete_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    transaction.delete()
    messages.success(request, 'Transaction deleted successfully!.')
    return redirect('transaction:transaction_list')