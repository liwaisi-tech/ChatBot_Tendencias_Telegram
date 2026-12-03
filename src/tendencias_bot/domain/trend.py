"""Una tendencia de búsqueda ya validada."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Trend:
    """`category_ids` es None cuando Google no trajo categoría.

    Eso es distinto de que Google diga "Otro" (el número 11).
    """

    term: str
    volume: int | None
    category_ids: tuple[int, ...] | None
