from django.shortcuts import render, redirect, get_object_or_404
from .forms import TransactionForm
from .models import Transaction
from django.contrib import messages

# Create your views here.

# Add transaction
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

# Create a Transaction List
def transaction_list(request):
    transactions = Transaction.objects.filter(user=request.user, is_deleted=False).order_by('-date') # Fetch all Transaction Records from the database
    return render(request, 'transaction/transaction_list.html', {'transactions': transactions})

# Edit an existing transaction
def edit_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user) # only own transaction
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction update successfully!')
            return redirect('transaction:transaction_list')
    else:
        form = TransactionForm(instance=transaction)
    return render(request, 'transaction/edit_transaction.html', {'form': form})

# Delete a transaction
def delete_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    transaction.is_deleted = True
    transaction.delete_at = timezone.now()
    transaction.save()
    messages.success(request, 'Transaction moved to trash.')
    return redirect('transaction:transaction_list')
    # if request.method == 'POST':
    #     transaction.delete()
    #     messages.success(request, 'Transaction deleted successfully!')
    #     return redirect('transaction:transaction_list')
    # return render(request, 'transaction/delete_transaction.html', {'transaction': transaction})