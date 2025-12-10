def get_current_month():
    pass

def get_last_day_of_month(year: int, month: int):
    from calendar import monthrange
    last_day: int = monthrange(year, month)[1]
    return last_day