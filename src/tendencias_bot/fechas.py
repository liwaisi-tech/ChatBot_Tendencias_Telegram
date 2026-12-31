"""Fechas que vienen, escritas una por una hasta el 31 de diciembre de 2027 (spec 007).

Países vacío quiere decir los 5. El aviso es cuántos días antes empieza a salir la fecha.
"""

from datetime import date

from tendencias_bot.domain.dates import UpcomingDate

DATES = (
    UpcomingDate(date(2026, 12, 24), "Nochebuena", (), 21),
    UpcomingDate(date(2026, 12, 25), "Navidad", (), 42),
    UpcomingDate(date(2026, 12, 31), "Fin de año", (), 21),
    UpcomingDate(date(2027, 1, 1), "Año Nuevo", (), 21),
    UpcomingDate(date(2027, 1, 6), "Día de Reyes", (), 21),
    UpcomingDate(date(2027, 1, 7), "Regreso a clases", ("MX",), 42),
    UpcomingDate(date(2027, 1, 11), "Regreso a clases", ("VE",), 42),
    UpcomingDate(date(2027, 1, 15), "Quincena", ("MX",), 21),
    UpcomingDate(date(2027, 1, 25), "Regreso a clases", ("CO",), 42),
    UpcomingDate(date(2027, 2, 2), "Día de la Candelaria", ("MX",), 21),
    UpcomingDate(date(2027, 2, 14), "San Valentín", ("PE", "CL", "VE", "AR", "MX"), 42),
    UpcomingDate(date(2027, 3, 1), "Regreso a clases", ("AR",), 42),
    UpcomingDate(date(2027, 3, 3), "Regreso a clases", ("CL",), 42),
    UpcomingDate(date(2027, 3, 8), "Día de la Mujer", (), 21),
    UpcomingDate(date(2027, 3, 8), "Regreso a clases", ("PE",), 42),
    UpcomingDate(date(2027, 3, 25), "Semana Santa", (), 21),
    UpcomingDate(date(2027, 4, 30), "Día del Niño", ("MX",), 42),
    UpcomingDate(date(2027, 5, 1), "Día del Trabajo", (), 21),
    UpcomingDate(date(2027, 5, 9), "Día de la Madre", ("CO", "PE", "CL", "VE"), 42),
    UpcomingDate(date(2027, 5, 10), "Día de la Madre", ("MX",), 42),
    UpcomingDate(date(2027, 5, 15), "Día del Maestro", ("MX",), 21),
    UpcomingDate(date(2027, 6, 20), "Día del Padre", (), 42),
    UpcomingDate(date(2027, 8, 28), "Día de los Abuelos", ("MX",), 21),
    UpcomingDate(date(2027, 9, 15), "Noche Mexicana (Fiestas Patrias)", ("MX",), 42),
    UpcomingDate(date(2027, 9, 18), "Amor y Amistad", ("CO",), 42),
    UpcomingDate(date(2027, 10, 17), "Día de la Madre", ("AR",), 42),
    UpcomingDate(date(2027, 10, 31), "Halloween", ("CO", "PE", "CL", "VE"), 21),
    UpcomingDate(date(2027, 11, 2), "Día de Muertos", ("MX",), 21),
    UpcomingDate(date(2027, 11, 26), "Black Friday", (), 42),
    UpcomingDate(date(2027, 12, 12), "Día de la Virgen de Guadalupe", ("MX",), 42),
    UpcomingDate(date(2027, 12, 15), "Quincena", ("MX",), 21),
    UpcomingDate(date(2027, 12, 16), "Inicio de las posadas", ("MX",), 42),
    UpcomingDate(date(2027, 12, 24), "Nochebuena", (), 21),
    UpcomingDate(date(2027, 12, 25), "Navidad", (), 42),
    UpcomingDate(date(2027, 12, 31), "Fin de año", (), 21),
)
