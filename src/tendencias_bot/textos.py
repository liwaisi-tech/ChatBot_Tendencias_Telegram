"""Textos que ve la persona (bot, consola y registro). Español de Colombia."""

SOURCE_NAMES = {
    "trends_internal": "página de tendencias",
    "trends_rss": "RSS de Tendencias",
}

ALREADY_QUERIED = "Hoy ya se consultó {source}: no se pide de nuevo, se usa lo guardado."
DOWNLOADED = "Se descargó {source} (pedidos a Google: {requests})."
RATE_LIMITED = (
    "Google pidió esperar (hubo demasiados pedidos) al consultar {source}. "
    "No se vuelve a intentar hoy."
)
DOWNLOAD_FAILED = "No se pudo descargar {source} Intentos: {requests}."
USING_SAVED = "Se usa la última respuesta guardada de {source}, capturada el {date}."
NOTHING_SAVED = "No hay ninguna respuesta guardada de {source}."
DAY_SUMMARY = "Resumen del {day}. Consultas: {queries}. Total de pedidos a Google: {requests}."
COVERAGE = (
    "Cobertura del {day}: {covered} de {total} tendencias traen una categoría "
    "distinta de «Otro» ({percent} %). Sin categoría: {uncategorized}."
)
STRUCTURE_CHANGED_NO_DATA = "Google cambió su página y no se pueden leer las tendencias: {error}."
STRUCTURE_FALLBACK = (
    "La estructura de la página cambió: se usa la última captura que sí se pudo leer, "
    "la del {date}."
)
HEADLINES_UNAVAILABLE = (
    "No se pudieron leer los titulares de prensa. Las tendencias se muestran sin titulares."
)
UNCATEGORIZED = "Tendencias sin categoría: {count}."
STRUCTURE_CHANGED = "No se pudo medir la cobertura de categorías: {error}."
EXPORTED = "Se copió la última captura a {path}."
NOTHING_TO_EXPORT = "No hay nada para exportar de {source}: primero corre la captura."
COMMAND_DESCRIPTION = (
    "Descarga y guarda las tendencias de Google de hoy, una vez por fuente y por día."
)
EXPORT_HELP = "Copia la última captura de cada fuente a tests/fixtures/ en vez de descargar."

TODAY_BUTTON = "Tendencias de hoy"
START = (
    "¡Hola! 👋 Te cuento de qué habla {country} hoy, según lo que más se busca en Google "
    "en las últimas 24 horas.\n\n"
    "Toca «Tendencias de hoy» para ver el resumen por temas: noticias y política, "
    "deportes, entretenimiento, y ciencia y tecnología.\n\n"
    "Escribe «ideas» para ver tendencias útiles para tu negocio, "
    "o «temas» para ver los temas que puedes pedir."
)
NO_DATA = "Hoy no tengo tendencias para mostrarte. 😕 Intenta de nuevo un poco más tarde."
NO_OTHERS = "Hoy no hay tendencias de otros temas."
DATE_LINE = "📅 Tendencias de {country} del {date}"
STALE_NOTICE = "⚠️ Google no pudo entregar las tendencias de hoy. Te muestro las del {date}."
CATEGORY_LINE = "{emoji} {name} ({total})"
NO_TRENDS = "sin tendencias hoy"
OTHERS_LINE = "🗂️ Otros ({total}). Escribe «ver otras» para verlas."
MORE_TRENDS = "…y {count} más"
SEE_OTHERS = "ver otras"
SEE_OTHERS_BUTTON = "Ver otras"
CANCEL_BUTTON = "Cancelar"
CANCEL_WORD = "cancelar"
CANCELLED = "Listo 👍"
DETAIL_INVITE = (
    "👇 ¿Quieres conocer el detalle de una categoría? Toca la que quieras ver, o «Cancelar» si no."
)
TREND_INVITE = "✍️ Escribe el nombre de una tendencia para ver de qué se trata."
NOT_FOUND = "🤔 No encontré «{text}» entre las tendencias de hoy. Este es el resumen:"
SEE_MORE = "🔎 ver más"
SEE_MORE_LINK = '  <a href="{url}">{text}</a>'
HEADLINE_LINE = "  📰 {title} — {source}"
HEADLINE_LINE_NO_SOURCE = "  📰 {title}"
NEWS_SEARCH_URL = (
    "https://news.google.com/search?q={query}&hl=es-419&gl={country}&ceid={country}:es-419"
)
MILLION_ONE = "1 millón+"
MILLIONS = "{count} millones+"
THOUSANDS = "{count} mil+"
MONTHS = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)
DATE_TEXT = "{day} de {month} de {year}"
MONTHS_SHORT = (
    "ene",
    "feb",
    "mar",
    "abr",
    "may",
    "jun",
    "jul",
    "ago",
    "sep",
    "oct",
    "nov",
    "dic",
)

# Las llaves son los valores de BotCategory.
CATEGORY_NAMES = {
    "news_politics": ("📰", "Noticias y política"),
    "sports": ("⚽", "Deportes"),
    "entertainment": ("🎬", "Entretenimiento"),
    "science_tech": ("🔬", "Ciencia y tecnología"),
}

COUNTRY_NAMES = {
    "CO": "Colombia",
    "PE": "Perú",
    "CL": "Chile",
    "VE": "Venezuela",
    "AR": "Argentina",
    "MX": "México",
}
UNSUPPORTED_COUNTRY = (
    "El país que escribiste en PAIS (archivo .env) no está en la lista: «{value}». "
    "Los valores admitidos son: {countries}. "
    "Escribe solo el código de dos letras, por ejemplo PAIS=PE."
)

MISSING_TOKEN = (
    "No encontré el token de Telegram. Crea el archivo .env copiando .env.example "
    "y pega en TELEGRAM_BOT_TOKEN el token que te dio BotFather."
)
TOKEN_REJECTED = (
    "Telegram no aceptó el token. Revisa que TELEGRAM_BOT_TOKEN en el archivo .env "
    "sea el que te dio BotFather, completo y sin espacios."
)
TELEGRAM_ERROR = "No se pudo hablar con Telegram. Revisa tu conexión a internet e intenta de nuevo."
ENV_NOT_UTF8 = (
    "No pude leer el archivo .env. Guárdalo de nuevo con la codificación UTF-8 "
    "y revisa que TELEGRAM_BOT_TOKEN tenga el token de BotFather."
)

BOT_COMMAND_DESCRIPTION = (
    "Pone a funcionar el bot de Telegram con las tendencias del país configurado."
)
BOT_STARTED = "El bot está en marcha. Escríbele en Telegram. Para detenerlo, pulsa Ctrl+C."
BOT_STOPPED = "El bot se detuvo. ¡Hasta pronto!"
BOT_UPDATE_FAILED = "No se pudo atender un mensaje ({error}). Se sigue con el siguiente."
BOT_OLD_MESSAGE_IGNORED = "Ignoré un mensaje que llegó mientras el bot estaba apagado."
BOT_DAY_SUMMARY = "Hoy {day}: {queries} consultas a Google, {answered} mensajes respondidos."

IDEAS_WORD = "ideas"
IDEA_WORD = "idea"
IDEAS_BUTTON = "Ideas para mi negocio"
BUSINESS_LINE = "Negocio: {business}"
TOPICS_WORD = "temas"
TOPICS_TITLE = "🧩 Temas que puedes pedir en «ideas»:"
TOPICS_EXAMPLE = "Ejemplo: ideas comida, entretenimiento"
TOPICS_LINE = "Temas: {topics}"
NO_TOPIC_IDEAS = (
    "Hoy no hay tendencias de {topics}. Escribe «ideas» para ver las de todos los temas."
)
POLITICS_NOTE = "La política no entra en las ideas para publicar."
UNKNOWN_NOTE = "No reconocí: {words}."
TOPICS_LIST_NOTE = "Temas que puedes usar: {topics}."
IDEAS_OTHERS_EMOJI = "🔖"
IDEAS_LINE = "{number}. {emoji} {trend}"
DATES_TITLE = "🗓️ Fechas que vienen"
TRENDS_TITLE = "🔥 Tendencias de hoy"
DATE_LINE_IDEAS = "{number}. {day} {month} · {name} {when}"
WHEN_TODAY = "(hoy)"
WHEN_TOMORROW = "(mañana)"
WHEN_DAYS = "(en {days} días)"
NO_DATES = "No tengo fechas cargadas para las próximas semanas."
NO_IDEAS = "Hoy no hay tendencias que sirvan para publicar. Intenta de nuevo más tarde."
NO_BUSINESS = (
    "Para darte ideas necesito saber cuál es tu negocio. Abre el archivo .env, escribe "
    "tu negocio en la línea RUBRO, por ejemplo: RUBRO=panadería en Bogotá, guarda el "
    "archivo y vuelve a arrancar el bot."
)
BUSINESS_TOO_LONG = (
    "RUBRO en el archivo .env tiene más de 200 caracteres. Escríbelo más corto, "
    "por ejemplo: RUBRO=panadería en Bogotá"
)
