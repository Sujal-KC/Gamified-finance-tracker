from django import template
import calendar

register = template.Library()

@register.filter
def get_month_name(month_number):
    return calendar.month_name[int(month_number)]

@register.filter
def to_year_range(start_year):
    from datetime import date
    current_year = date.today().year
    return range(start_year, current_year + 1)