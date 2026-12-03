"""Categorías del bot a partir de los números de categoría de Google."""

from dataclasses import dataclass
from enum import Enum

from tendencias_bot.domain.trend import Trend


class BotCategory(Enum):
    NEWS_POLITICS = "news_politics"
    SPORTS = "sports"
    ENTERTAINMENT = "entertainment"
    SCIENCE_TECH = "science_tech"
    OTHERS = "others"


# El orden de esta lista es la prioridad cuando una tendencia trae varias categorías.
GOOGLE_IDS_BY_CATEGORY = (
    (BotCategory.NEWS_POLITICS, {14, 10}),
    (BotCategory.SPORTS, {17}),
    (BotCategory.ENTERTAINMENT, {4}),
    (BotCategory.SCIENCE_TECH, {15, 18}),
)
GOOGLE_OTHER_ID = 11


@dataclass(frozen=True)
class Coverage:
    total: int
    covered: int
    uncategorized: int

    @property
    def percent(self):
        return 100 * self.covered / self.total if self.total else 0


def classify(trend: Trend) -> BotCategory | None:
    """Devuelve la categoría del bot, u None si Google no trajo categoría."""
    if trend.category_ids is None:
        return None
    for category, google_ids in GOOGLE_IDS_BY_CATEGORY:
        if google_ids.intersection(trend.category_ids):
            return category
    return BotCategory.OTHERS


def measure_coverage(trends) -> Coverage:
    """Cuenta las tendencias con algún número de categoría distinto de «Otro» (11)."""
    covered = sum(
        1
        for trend in trends
        if trend.category_ids is not None
        and any(item != GOOGLE_OTHER_ID for item in trend.category_ids)
    )
    uncategorized = sum(1 for trend in trends if trend.category_ids is None)
    return Coverage(len(trends), covered, uncategorized)
