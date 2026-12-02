"""Textos que ve la persona (consola y registro). Español de Colombia."""

SOURCE_NAMES = {
    "trends_internal": "servicio interno de Tendencias actuales",
    "trends_rss": "RSS de Tendencias",
}

ALREADY_QUERIED = "Hoy ya se consultó {source}: no se pide de nuevo, se usa lo guardado."
DOWNLOADED = "Se descargó {source} ({requests} pedidos a Google)."
RATE_LIMITED = (
    "Google pidió esperar (hubo demasiados pedidos) al consultar {source}. "
    "No se vuelve a intentar hoy."
)
DOWNLOAD_FAILED = "No se pudo descargar {source} después de {requests} intentos."
USING_SAVED = "Se usa la última respuesta guardada de {source}, capturada el {date}."
NOTHING_SAVED = "No hay ninguna respuesta guardada de {source}."
DAY_SUMMARY = "Resumen del {day}: {queries} consultas, con {requests} pedidos a Google en total."
EXPORTED = "Se copió la última captura a {path}."
NOTHING_TO_EXPORT = "No hay nada para exportar de {source}: primero corre la captura."
COMMAND_DESCRIPTION = (
    "Descarga y guarda las tendencias de Google de hoy, una vez por fuente y por día."
)
EXPORT_HELP = "Copia la última captura de cada fuente a tests/fixtures/ en vez de descargar."
