"""Resumen del día: las tendencias agrupadas por categoría del bot."""

from dataclasses import dataclass

from tendencias_bot.domain.categories import BotCategory, classify
from tendencias_bot.domain.trend import Trend

TOP_SIZE = 5
SHOWN_CATEGORIES = (
    BotCategory.NEWS_POLITICS,
    BotCategory.SPORTS,
    BotCategory.ENTERTAINMENT,
    BotCategory.SCIENCE_TECH,
)


@dataclass(frozen=True)
class CategorySummary:
    category: BotCategory
    total: int
    top: tuple[Trend, ...]


@dataclass(frozen=True)
class Summary:
    categories: tuple[CategorySummary, ...]
    others: tuple[Trend, ...]
    uncategorized: int


def sort_by_volume(trends) -> list[Trend]:
    """De mayor a menor volumen; sin volumen al final; empates en el orden de Google."""
    return sorted(trends, key=lambda item: -1 if item.volume is None else item.volume, reverse=True)


def category_trends(trends, category: BotCategory) -> list[Trend]:
    """Todas las tendencias de una categoría, de mayor a menor volumen."""
    return sort_by_volume(trend for trend in trends if classify(trend) == category)


def build_summary(trends) -> Summary:
    groups = {category: [] for category in (*SHOWN_CATEGORIES, BotCategory.OTHERS)}
    uncategorized = 0
    for trend in trends:
        category = classify(trend)
        if category is None:
            uncategorized += 1
        else:
            groups[category].append(trend)
    categories = tuple(
        CategorySummary(
            category, len(groups[category]), tuple(sort_by_volume(groups[category])[:TOP_SIZE])
        )
        for category in SHOWN_CATEGORIES
    )
    return Summary(categories, tuple(sort_by_volume(groups[BotCategory.OTHERS])), uncategorized)
