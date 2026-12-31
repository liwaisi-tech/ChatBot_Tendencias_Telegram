"""Palabras de política que nunca salen en «ideas» (spec 007, C2b).

Cualquier persona puede agregar o quitar palabras: una por línea,
entre comillas y con coma al final.
Las tildes y las mayúsculas no importan.
Solo cuenta si la palabra aparece completa en la tendencia.
Esta lista solo se usa en «ideas»; el resumen y el detalle no la tocan.
"""

BLOCKED_WORDS = (
    "decreto",
    "hezbolá",
    "presidente",
    "presidenta",
    "congreso",
    "senado",
    "elecciones",
    "ministro",
    "ministra",
    "gobierno",
    "guerra",
    "reforma",
)
