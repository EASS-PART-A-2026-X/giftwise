"""Birthday arithmetic, kept free of the web and database layers so it is easy to test."""

import calendar
from datetime import date


def birthday_in_year(birthday: date, year: int) -> date:
    """The day someone celebrates in `year`. 29 February falls on 28 February in other years."""
    if birthday.month == 2 and birthday.day == 29 and not calendar.isleap(year):
        return date(year, 2, 28)
    return birthday.replace(year=year)


def next_birthday(birthday: date, today: date) -> date:
    """The next birthday on or after `today` (today counts)."""
    this_year = birthday_in_year(birthday, today.year)
    if this_year >= today:
        return this_year
    return birthday_in_year(birthday, today.year + 1)
