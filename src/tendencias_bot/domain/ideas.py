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


def _eligible(trends, blocked_words) -> list[Trend]:
    """Las tendencias aptas: con categoría de Google, sin política y sin palabras fuera."""
    blocked = _blocked_pattern(blocked_words)
    return [
        trend
        for trend in trends
        if trend.category_ids is not None
        and classify(trend) != BotCategory.NEWS_POLITICS
        and not (blocked and blocked.search(plain_text(trend.term)))
    ]


def _pick_by_topics(eligible, topics) -> list[Trend]:
    """Por turnos, en el orden de los temas: cada uno toma su tendencia de mayor volumen."""
    queues = [
        [trend for trend in sort_by_volume(eligible) if set(trend.category_ids) & set(topic)]
        for topic in topics
    ]
    picked = []
    while len(picked) < IDEAS_SIZE and any(queues):
        for queue in queues:
            while queue and queue[0] in picked:
                queue.pop(0)
            if queue and len(picked) < IDEAS_SIZE:
                picked.append(queue.pop(0))
    return picked


def pick_ideas(trends, blocked_words, topics=None) -> list[Trend]:
    """Las tendencias aptas para «ideas», de mayor a menor volumen.

    Una tendencia con alguna de las palabras de `blocked_words` queda fuera y no ocupa su tema.
    Sin `topics`, sale la de mayor volumen de cada tema de Google (su primer número).
    Con `topics` (grupos de números de Google, en el orden en que la persona los escribió),
    salen solo las de esos temas, por turnos, sin repetir y sin completar con otros temas.
    """
    eligible = _eligible(trends, blocked_words)
    if topics is not None:
        return sort_by_volume(_pick_by_topics(eligible, topics))
    by_theme = {}
    for trend in sort_by_volume(eligible):
        by_theme.setdefault(trend.category_ids[0], trend)
    return sort_by_volume(by_theme.values())[:IDEAS_SIZE]
