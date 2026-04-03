from django.contrib import admin
from .models import Expense, Budget,Achievement, UserAchievement

# Registered models here.
admin.site.register(Expense)
admin.site.register(Budget)
admin.site.register(Achievement)
admin.site.register(UserAchievement)
