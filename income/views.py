from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Income
from .forms import IncomeForm

# Create your views here.
@login_required
def add_income(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            income  = form.save(commit=False)
            income.user = request.user # Associate income with logged-in user
            income.save()
            return redirect('income:income_list')
    else:
        form = IncomeForm()
    return render(request, 'income/add_income.html', {'form': form})

@login_required
def income_list(request):
    incomes = Income.objects.filter(user=request.user).order_by('-date') # Fetch incomes for logged-in user
    return render(request, 'income/income_list.html', {'incomes': incomes})

@login_required
def income_detail(request, income_id):
    income = Income.objects.get(id=income_id, user=request.user)
    return render(request, 'income/income_detail.html', {'income': income})

@login_required
def income_edit(request, income_id):
    income = get_object_or_404(Income, id=income_id, user=request.user)
    
    if request.method == 'POST':
        form = IncomeForm(request.POST, instance=income)
        if form.is_valid():
            form.save()
            return redirect('income:income_detail', income_id=income_id)
    else:
        form = IncomeForm(instance=income)
    return render(request, 'income/edit_income.html', {
        'income': income,
        'form': form
    })

@login_required
def income_delete(request, income_id):
    income = get_object_or_404(Income, id=income_id, user=request.user)
    if request.method == 'POST':
        income.delete()
        return redirect('income:income_list')
    return render(request, 'income/income_delete.html', {
        'income': income
        })