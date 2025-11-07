from django.shortcuts import render, redirect, get_object_or_404
from .models import Transaction
from .forms import TransactionForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required

# Create your views here.
# Create a Transaction List
@login_required
# Only fetch transaction of the logged-in user
def transaction_list(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    return render(request, 'transaction/transaction_list.html', {'transactions': transactions})


# Add transaction
@login_required
def add_transaction(request):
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