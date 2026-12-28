"""Ideas para publicar: tendencias del día de temas distintos, sin noticias ni política."""

from tendencias_bot.domain.categories import BotCategory, classify
from tendencias_bot.domain.summary import sort_by_volume
from tendencias_bot.domain.trend import Trend

IDEAS_SIZE = 5


def pick_ideas(trends) -> list[Trend]:
    """De cada tema (primer número de Google), la tendencia apta de mayor volumen."""
    eligible = [
        trend
        for trend in trends
        if trend.category_ids is not None and classify(trend) != BotCategory.NEWS_POLITICS
    ]
    by_theme = {}
    for trend in sort_by_volume(eligible):
        by_theme.setdefault(trend.category_ids[0], trend)
    return sort_by_volume(by_theme.values())[:IDEAS_SIZE]
