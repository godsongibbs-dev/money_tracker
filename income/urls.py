from django.urls import path
from . import views

app_name = 'income'

urlpatterns = [
    path('add/', views.add_income, name='add_income'),
    path('', views.income_list, name='income_list'),
    path('<int:income_id>/', views.income_detail, name='income_detail'),
    path('<int:income_id>/edit/', views.income_edit, name='income_edit'),
    path('<int:income_id>/delete/', views.income_delete, name='income_delete'),
]
