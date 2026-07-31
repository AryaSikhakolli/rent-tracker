from datetime import date, datetime
import calendar

def get_three_months():
    """Return previous, current, and next month as (year, month) tuples."""
    today = date.today()
    
    # Current month
    current = (today.year, today.month)
    
    # Previous month
    if today.month == 1:
        previous = (today.year - 1, 12)
    else:
        previous = (today.year, today.month - 1)
    
    # Next month
    if today.month == 12:
        next_month = (today.year + 1, 1)
    else:
        next_month = (today.year, today.month + 1)
    
    return previous, current, next_month

def month_key(year, month):
    """Return string key like '2026-06'."""
    return f"{year}-{month:02d}"

def month_label(year, month):
    """Return display label like 'June 2026'."""
    return datetime(year, month, 1).strftime("%B %Y")

def get_three_month_info():
    """Return list of dicts with key and label for the three months."""
    previous, current, next_month = get_three_months()
    return [
        {"key": month_key(*previous), "label": month_label(*previous), "type": "previous"},
        {"key": month_key(*current), "label": month_label(*current), "type": "current"},
        {"key": month_key(*next_month), "label": month_label(*next_month), "type": "next"},
    ]

def is_overdue(due_day, year, month):
    """Check if a payment is overdue for a given month."""
    today = date.today()
    try:
        due_date = date(year, month, int(due_day))
        return today > due_date
    except ValueError:
        # Handle end of month edge cases
        last_day = calendar.monthrange(year, month)[1]
        due_date = date(year, month, min(int(due_day), last_day))
        return today > due_date
