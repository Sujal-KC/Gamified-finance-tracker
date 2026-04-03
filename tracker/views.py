from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.contrib.auth.models import User
from datetime import date, datetime
from .models import Expense, Budget
from .utils import check_achievements
from django.views.decorators.http import require_POST
from django.contrib.auth import authenticate, login, logout

#View for dashboard
@login_required
def dashboard(request):
    user = request.user
    today = date.today()

    

    # Selected month/year (fallback = current)
    month = int(request.GET.get("month", today.month))
    year = int(request.GET.get("year", today.year))

    # Expenses for selected month/year
    monthly_expenses = Expense.objects.filter(
        user=user,
        date__year=year,
        date__month=month
    )

    total_expense = monthly_expenses.aggregate(
        total=Sum("amount")
    )["total"] or 0

    # Monthly Income
    try:
        income_obj = Budget.objects.get(
            user=user,
            month=month,
            year=year
        )
        monthly_income = income_obj.amount
    except Budget.DoesNotExist:
        monthly_income = 0

    # Savings
    savings = monthly_income - total_expense

    # Percentage spent
    spent_percent = (
        (total_expense / monthly_income) * 100
        if monthly_income > 0 else 0
    )

    # Recent transactions
    recent_transactions = monthly_expenses.order_by("-date")[:5]

    # 🔹 Months list for dropdown
    months = list(range(1, 13))
    
    new_achievements = check_achievements(request.user)
    for ach in new_achievements:
        messages.success(
         request,
         f"🏆 Achievement unlocked: {ach}"
     )

    context = {
        "expenses": monthly_expenses,
        "monthly_income": monthly_income,
        "total_expense": total_expense,
        "savings": savings,
        "spent_percent": round(spent_percent, 2),
        "recent_transactions": recent_transactions,

        # Dropdown helpers
        "months": months,
        "selected_month": month,
        "selected_year": year,
    }

    return render(request, "tracker/dashboard.html", context)

# View for leaderboard
@login_required
def leaderboard(request):
    today = date.today()
    leaderboard_data = []

    for user in User.objects.all():
        total_spent = Expense.objects.filter(
            user=user,
            date__year=today.year,
            date__month=today.month
        ).aggregate(total=Sum("amount"))["total"] or 0

        try:
            income = Budget.objects.get(
                user=user,
                month=today.month,
                year=today.year
            ).amount
        except Budget.DoesNotExist:
            income = 0

        savings_percent = (
            ((income - total_spent) / income) * 100
            if income > 0 else 0
        )

        leaderboard_data.append({
            "username": user.username,
            "savings_percent": round(savings_percent, 2)
        })

    leaderboard_data.sort(
        key=lambda x: x["savings_percent"],
        reverse=True
    )

    return render(
        request,
        "tracker/leaderboard.html",
        {"leaderboard": leaderboard_data}
    )

# ADD EXPENSE
@login_required
def add_expense(request):
    if request.method == "POST":
        try:
            amount = request.POST.get("amount")
            category = request.POST.get("category")
            date_str = request.POST.get("date")
            note = request.POST.get("note", "")

            expense_date = datetime.strptime(date_str, "%Y-%m-%d").date()

            expense = Expense.objects.create(
                user=request.user,
                amount=amount,
                category=category,
                date=expense_date,
                note=note
            )

            messages.success(request, "✅ Expense added successfully!")
            return redirect("dashboard")

        except Exception as e:
            messages.error(request, f"❌ Error: {str(e)}")
            return redirect("add_expense")

    return render(request, "tracker/add_expense.html")

# EDIT EXPENSE
@login_required
def edit_expense(request, expense_id):
    expense = get_object_or_404(
        Expense,
        id=expense_id,
        user=request.user
    )

    if request.method == "POST":
        expense.amount = request.POST.get("amount")
        expense.category = request.POST.get("category")
        expense.date = request.POST.get("date")
        expense.note = request.POST.get("note")
        expense.save()

        messages.success(request, "✏️ Expense updated successfully!")
        return redirect("dashboard")

    return render(
        request,
        "tracker/edit_expense.html",
        {"expense": expense}
    )

# DELETE EXPENSE
@login_required
def delete_expense(request, expense_id):
    expense = get_object_or_404(
        Expense,
        id=expense_id,
        user=request.user
    )

    if request.method == "POST":
        expense.delete()
        messages.success(request, "🗑️ Expense deleted successfully!")
        return redirect("dashboard")

    return render(
        request,
        "tracker/delete_expense.html",
        {"expense": expense}
    )

# SET / UPDATE MONTHLY INCOME
@login_required
def set_income(request):
    today = date.today()

    if request.method == "POST":
        amount = request.POST.get("amount")

        Budget.objects.update_or_create(
            user=request.user,
            month=today.month,
            year=today.year,
            defaults={"amount": amount}
        )

        messages.success(request, "✅ Monthly income saved successfully!")
        return redirect("dashboard")

    return render(request, "tracker/set_income.html")

# Add monthly income
@login_required
def set_income(request):
    today = date.today()

    if request.method == "POST":
        amount = request.POST.get("amount")

        Budget.objects.update_or_create(
            user=request.user,
            month=today.month,
            year=today.year,
            defaults={"amount": amount}
        )

        messages.success(request, "✅ Monthly income saved successfully!")
        return redirect("dashboard")

    return render(request, "tracker/set_income.html")

#register
def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == "POST":
        username = request.POST.get("username")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        User.objects.create_user(username=username, password=password1)
        messages.success(request, "Account created successfully! Please login.")
        return redirect('login')

    return render(request, "tracker/register.html")

#log in
def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            return render(request, "tracker/login.html", {
                "error": "Invalid username or password"
            })

    return render(request, "tracker/login.html")

#log out
@require_POST
def user_logout(request):
    logout(request)
    return redirect("login")

#monthly summary graph
@login_required
def monthly_summary(request):
    user = request.user
    today = date.today()

    month = int(request.GET.get("month", today.month))
    year = int(request.GET.get("year", today.year))

    # 🚫 Prevent future months
    if year > today.year or (year == today.year and month > today.month):
        month = today.month
        year = today.year

    # 1️⃣ Monthly expenses
    expenses = Expense.objects.filter(
        user=user,
        date__year=year,
        date__month=month
    )

    total_expense = expenses.aggregate(
        total=Sum("amount")
    )["total"] or 0

    # 2️⃣ Monthly income
    try:
        income_obj = Budget.objects.get(
            user=user,
            month=month,
            year=year
        )
        monthly_income = income_obj.amount
    except Budget.DoesNotExist:
        monthly_income = 0

    # 3️⃣ Savings
    savings = monthly_income - total_expense

    # 4️⃣ Category-wise breakdown
    category_data = expenses.values("category").annotate(
        total=Sum("amount")
    )

    # 5️⃣ Graph data
    labels = ["Income", "Expense"]
    values = [float(monthly_income), float(total_expense)]

    # Pie chart data
    pie_labels = [row["category"] for row in category_data]
    pie_values = [float(row["total"]) for row in category_data]


    context = {
        "month": month,
        "year": year,
        "monthly_income": monthly_income,
        "total_expense": total_expense,
        "savings": savings,
        "category_data": category_data,
        "labels": labels,
        "values": values,
        "pie_labels": pie_labels,
        "pie_values": pie_values,
    }

    return render(request, "tracker/monthly_summary.html", context)

def home(request):
    return render (request,"tracker/home.html")
 
def about(request):
    return render (request,"tracker/about.html")

def pricing(request):
    return render (request,"tracker/pricing.html")