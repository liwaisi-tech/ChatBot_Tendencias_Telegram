"""Fechas que vienen: las del país que caen dentro de su aviso, de 2 a 3."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta

DATES_MAX = 3
DATES_MIN = 2


@dataclass(frozen=True)
class UpcomingDate:
    date: date
    name: str
    countries: tuple[str, ...]  # vacío quiere decir los 6 países
    notice_days: int


def pick_dates(dates: Iterable[UpcomingDate], country: str, today: date) -> list[UpcomingDate]:
    """Las del país entre hoy y hoy más su aviso (máximo 3); si son menos de 2, se completa."""
    upcoming = sorted(
        (
            item
            for item in dates
            if item.date >= today and country in (item.countries or (country,))
        ),
        key=lambda item: item.date,
    )
    inside = [item for item in upcoming if item.date <= today + timedelta(item.notice_days)]
    chosen = inside[:DATES_MAX]
    if len(chosen) < DATES_MIN:
        chosen += [item for item in upcoming if item not in chosen][: DATES_MIN - len(chosen)]
    return [item for item in upcoming if item in chosen]
