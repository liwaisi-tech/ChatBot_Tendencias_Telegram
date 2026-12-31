"""Ideas para publicar: tendencias del día de temas distintos, sin noticias ni política."""

import re
import unicodedata

from tendencias_bot.domain.categories import BotCategory, classify
from tendencias_bot.domain.summary import sort_by_volume
from tendencias_bot.domain.trend import Trend

IDEAS_SIZE = 5


def plain_text(text: str) -> str:
    """El texto en minúsculas y sin tildes."""
    decomposed = unicodedata.normalize("NFD", text.casefold())
    return "".join(char for char in decomposed if unicodedata.category(char) != "Mn")


def _blocked_pattern(blocked_words):
    """Una expresión que encuentra cualquiera de las palabras, completa."""
    words = "|".join(re.escape(plain_text(word)) for word in blocked_words if word.strip())
    return re.compile(rf"\b(?:{words})\b") if words else None


def pick_ideas(trends, blocked_words) -> list[Trend]:
    """De cada tema (primer número de Google), la tendencia apta de mayor volumen.

    Una tendencia con alguna de las palabras de `blocked_words` queda fuera y no ocupa su tema.
    """
    blocked = _blocked_pattern(blocked_words)
    eligible = [
        trend
        for trend in trends
        if trend.category_ids is not None
        and classify(trend) != BotCategory.NEWS_POLITICS
        and not (blocked and blocked.search(plain_text(trend.term)))
    ]
    by_theme = {}
    for trend in sort_by_volume(eligible):
        by_theme.setdefault(trend.category_ids[0], trend)
    return sort_by_volume(by_theme.values())[:IDEAS_SIZE]
