"""Une los titulares del RSS con las tendencias de la página."""

from dataclasses import replace

from tendencias_bot.domain.trend import Trend


def attach_headlines(trends: list[Trend], rss_trends: list[Trend]) -> list[Trend]:
    """Devuelve las mismas tendencias, en el mismo orden, con titulares si el término coincide."""
    by_term = {trend.term.casefold(): trend.headlines for trend in rss_trends}
    return [replace(trend, headlines=by_term.get(trend.term.casefold(), ())) for trend in trends]
