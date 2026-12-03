"""Una tendencia de búsqueda ya validada."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Headline:
    """Un titular de prensa que Google asocia a una tendencia."""

    title: str
    source: str | None
    url: str


@dataclass(frozen=True)
class Trend:
    """`category_ids` es None cuando Google no trajo categoría.

    Eso es distinto de que Google diga "Otro" (el número 11).
    """

    term: str
    volume: int | None
    category_ids: tuple[int, ...] | None
    headlines: tuple[Headline, ...] = ()
