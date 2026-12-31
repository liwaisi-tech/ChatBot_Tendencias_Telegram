"""Temas que la persona puede pedir en «ideas» (spec 007-mejora).

Cada tema tiene tres datos, en este orden:
- su nombre, tal como lo ve la persona;
- las palabras con las que se puede pedir, sin tildes y en minúsculas;
- los números de categoría de Google Trends que le corresponden.

Para agregar una palabra a un tema, escríbela entre comillas y con coma
dentro de las palabras de ese tema. Una palabra no puede estar en dos temas.
Las palabras de relleno se ignoran al leer el mensaje; tampoco pueden ser palabras de temas.
Las palabras de política no son un tema: el bot les responde con una nota.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Topic:
    name: str
    words: tuple[str, ...]
    category_ids: tuple[int, ...]


TOPICS = (
    Topic("Ciencia y tecnología", ("tecnologia", "tech", "tecno", "ciencia"), (15, 18)),
    Topic(
        "Entretenimiento",
        ("entretenimiento", "entretencion", "farandula", "espectaculos"),
        (4,),
    ),
    Topic("Deportes", ("deportes", "deporte", "futbol"), (17,)),
    Topic("Comida y bebida", ("comida", "comidas", "bebida", "bebidas", "gastronomia"), (5,)),
    Topic("Belleza y moda", ("belleza", "moda"), (2,)),
    Topic("Compras", ("compras", "ofertas"), (16,)),
    Topic("Salud", ("salud",), (7,)),
    Topic("Viajes y transporte", ("viajes", "turismo", "transporte"), (19,)),
    Topic("Mascotas y animales", ("mascotas", "animales"), (13,)),
    Topic("Negocios y finanzas", ("negocios", "finanzas", "economia"), (3,)),
    Topic("Juegos", ("juegos", "videojuegos"), (6,)),
    Topic("Autos y vehículos", ("autos", "carros", "motos", "vehiculos"), (1,)),
    Topic("Empleo y educación", ("empleo", "trabajo", "educacion"), (9,)),
    Topic("Clima", ("clima",), (20,)),
    Topic("Pasatiempos", ("pasatiempos", "hobbies"), (8,)),
)

FILLER_WORDS = (
    "ideas", "idea", "y", "e", "o", "de", "del", "la", "las", "el", "los", "en", "con",
    "para", "mi", "mis", "negocio", "sobre", "incluye", "incluir", "tendencia",
    "tendencias", "tema", "temas", "seccion", "secciones", "solo", "quiero", "dame",
    "usando", "usar", "usa", "me", "por", "favor", "hoy",
)  # fmt: skip

POLITICS_WORDS = ("politica", "gobierno", "noticias")
