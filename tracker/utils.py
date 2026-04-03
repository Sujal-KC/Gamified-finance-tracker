from datetime import date, timedelta
from django.db.models import Sum
from .models import Expense, Budget, Achievement, UserAchievement


def check_achievements(user):
    today = date.today()
    new_achievements = []

    # --- 1. First Step 🟢 ---
    if not UserAchievement.objects.filter(user=user, achievement__name="First Step 🟢").exists():
        if Expense.objects.filter(user=user).exists():
            try:
                achievement = Achievement.objects.get(name="First Step 🟢")
                UserAchievement.objects.create(user=user, achievement=achievement)
                new_achievements.append(achievement.name)
            except Achievement.DoesNotExist:
                pass

    # --- 2. Budget Master 💰 ---
    try:
        budget = Budget.objects.get(user=user, month=today.month, year=today.year)

        total_expense = Expense.objects.filter(
            user=user,
            date__year=today.year,
            date__month=today.month
        ).aggregate(total=Sum("amount"))["total"] or 0

        expense_count = Expense.objects.filter(
            user=user,
            date__year=today.year,
            date__month=today.month
        ).count()

        if (
            expense_count > 0 and
            total_expense <= budget.amount and
            not UserAchievement.objects.filter(
                user=user, achievement__name="Budget Master 💰"
            ).exists()
        ):
            achievement = Achievement.objects.get(name="Budget Master 💰")
            UserAchievement.objects.create(user=user, achievement=achievement)
            new_achievements.append(achievement.name)

    except Budget.DoesNotExist:
        pass
    except Achievement.DoesNotExist:
        pass

    # --- 3. Consistent Saver 🔥 ---
    months_checked = 0

    for i in range(3):
        check_date = today.replace(day=1) - timedelta(days=30 * i)
        try:
            budget = Budget.objects.get(user=user, month=check_date.month, year=check_date.year)

            total_expense = Expense.objects.filter(
                user=user,
                date__year=check_date.year,
                date__month=check_date.month
            ).aggregate(total=Sum("amount"))["total"] or 0

            expense_count = Expense.objects.filter(
                user=user,
                date__year=check_date.year,
                date__month=check_date.month
            ).count()

            if expense_count > 0 and total_expense <= budget.amount:
                months_checked += 1
            else:
                break

        except Budget.DoesNotExist:
            break

    if (
        months_checked == 3 and
        not UserAchievement.objects.filter(
            user=user, achievement__name="Consistent Saver 🔥"
        ).exists()
    ):
        try:
            achievement = Achievement.objects.get(name="Consistent Saver 🔥")
            UserAchievement.objects.create(user=user, achievement=achievement)
            new_achievements.append(achievement.name)
        except Achievement.DoesNotExist:
            pass

    # --- 4. Top Saver 🏆 ---
    budgets = Budget.objects.filter(month=today.month, year=today.year)
    savings = {}

    for b in budgets:
        total_expense = Expense.objects.filter(
            user=b.user,
            date__year=today.year,
            date__month=today.month
        ).aggregate(total=Sum("amount"))["total"] or 0

        expense_count = Expense.objects.filter(
            user=b.user,
            date__year=today.year,
            date__month=today.month
        ).count()

        # ⛔ skip users with no expenses
        if expense_count == 0:
            continue

        savings[b.user.id] = b.amount - total_expense

    if savings:
        top_user_id = max(savings, key=savings.get)

        if (
            top_user_id == user.id and
            not UserAchievement.objects.filter(
                user=user, achievement__name="Top Saver 🏆"
            ).exists()
        ):
            try:
                achievement = Achievement.objects.get(name="Top Saver 🏆")
                UserAchievement.objects.create(user=user, achievement=achievement)
                new_achievements.append(achievement.name)
            except Achievement.DoesNotExist:
                pass

    # --- 5. Comeback King 📈 ---
    try:
        prev_month = today.replace(day=1) - timedelta(days=30)

        budget_prev = Budget.objects.get(user=user, month=prev_month.month, year=prev_month.year)
        budget_curr = Budget.objects.get(user=user, month=today.month, year=today.year)

        total_prev = Expense.objects.filter(
            user=user,
            date__year=prev_month.year,
            date__month=prev_month.month
        ).aggregate(total=Sum("amount"))["total"] or 0

        total_curr = Expense.objects.filter(
            user=user,
            date__year=today.year,
            date__month=today.month
        ).aggregate(total=Sum("amount"))["total"] or 0

        if (
            total_curr > 0 and
            (budget_curr.amount - total_curr) > (budget_prev.amount - total_prev) and
            not UserAchievement.objects.filter(
                user=user, achievement__name="Comeback King 📈"
            ).exists()
        ):
            achievement = Achievement.objects.get(name="Comeback King 📈")
            UserAchievement.objects.create(user=user, achievement=achievement)
            new_achievements.append(achievement.name)

    except Budget.DoesNotExist:
        pass
    except Achievement.DoesNotExist:
        pass

    return new_achievements