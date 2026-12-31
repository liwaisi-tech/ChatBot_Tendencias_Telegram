# Respuestas guardadas

Aquí van respuestas reales de Google y Telegram, guardadas para que las pruebas no usen la red.
Cada archivo lleva en su nombre la fecha de captura, por ejemplo `trends_internal_CO_2026-12-27.html`.
No guardes aquí tokens ni datos personales.

## Respuestas de Telegram

Capturadas el 2026-12-27 con el bot real, sin token en los archivos.
Están anonimizadas: se conservan todos los campos que devuelve Telegram, pero los ids, nombres, usuario, `update_id`, `message_id` y `date` se cambiaron por valores ficticios.

- `telegram_get_me_2026-12-27.json`: respuesta de `getMe`. Se usa para comprobar el token al arrancar el bot.
- `telegram_get_updates_2026-12-27.json`: respuesta de `getUpdates` con un mensaje de texto («Tendencias de hoy»).
- `telegram_send_message_2026-12-27.json`: respuesta de `sendMessage` tras enviar «Hola».
- `telegram_unauthorized_2026-12-27.json`: respuesta de `getMe` con un token inválido (401).

## Capturas por país (spec 006)

Capturadas el 2026-12-27, una petición tras otra, sin cambiar el user-agent.
La página está recortada al bloque `<script class="ds:0">`, igual que la del 2026-12-02.

- `trends_internal_{CO,PE,CL,VE,AR}_2026-12-27.html`: página de «Tendencias actuales» de cada país (`geo=<país>&hl=es-419&hours=24`).
- `trends_rss_{CO,PE,CL,VE,AR}_2026-12-27.xml`: RSS de Google Trends de cada país (`geo=<país>`).

Capturadas el 2026-12-31 para México, con el mismo método y sin cambiar el user-agent.
La página está recortada al bloque `<script class="ds:0">`.

- `trends_internal_MX_2026-12-31.html`: página de «Tendencias actuales» de México (`geo=MX&hl=es-419&hours=24`).
- `trends_rss_MX_2026-12-31.xml`: RSS de Google Trends de México (`geo=MX`).
