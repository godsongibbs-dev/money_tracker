from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Income
from .forms import IncomeForm

# Create your views here.
@login_required
def add_icome(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            income  = form.save(commit=False)
            income.user = request.user # Associate income with logged-in user
            income.save()
            return redirect('income:income_list')
    else:
        form = IncomeForm()
    return render(request, 'income/income_form.html', {'form': form})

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
    income = Income.objects.get(id=income_id, user=request.user)
    if request.method == 'POST':
        form = IncomeForm(request.POST, instance=income)
        if form.is_valid():
            form.save()
            return redirect('income:income_detail', income_id=income_id)
        else:
            form = IncomeForm(instance=income)
    return render(request, 'income/income_form.html', {'form': form})

@login_required
def income_delete(request, income_id):
    income = Income.objects.get(id=income_id, user=request.user)
    if request.method == 'POST':
        income.delete()
        return redirect('income:income_list')
    return render(request, 'income/income_confirm_delete.html', {'income': income})