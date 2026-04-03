from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('home/',views.home,name='home'),
    path('about/',views.about,name='about'),
    path('pricing/',views.pricing,name='pricing'),
    path('dashboard/',views.dashboard, name='dashboard'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('add-expense/', views.add_expense, name='add_expense'),
    path("edit-expense/<int:expense_id>/", views.edit_expense, name="edit_expense"),
    path("delete-expense/<int:expense_id>/", views.delete_expense, name="delete_expense"),
    path('set-income/', views.set_income, name='set_income'),
    path('register/', views.register_view, name='register'),
    path('login/', views.user_login, name='login'),
    path("logout/", views.user_logout, name="logout"),
    path("monthly-summary/", views.monthly_summary, name="monthly_summary"),

]
