# Respuestas guardadas

Aquí van respuestas reales de Google y Telegram, guardadas para que las pruebas no usen la red.
Cada archivo lleva en su nombre la fecha de captura, por ejemplo `trends_co_2026-12-01.json`.
No guardes aquí tokens ni datos personales.

## Excepción: archivos `_doc_`

Los archivos `telegram_*_doc_*.json` siguen la forma de la documentación oficial de la API de bots (https://core.telegram.org/bots/api).
No se capturaron: el bot todavía no existe. Es una excepción aprobada por la responsable el 2026-12-07.
Se reemplazan por capturas reales cuando el bot exista.

## Archivos de este grupo

- `telegram_get_me_doc_2026-12-07.json`: respuesta de `getMe` con la forma de la documentación (valores inventados, sin token). Se usa para comprobar el token al arrancar el bot.

## Capturas por país (spec 006)

Capturadas el 2026-12-27, una petición tras otra, sin cambiar el user-agent.
La página está recortada al bloque `<script class="ds:0">`, igual que la del 2026-12-02.

- `trends_internal_{CO,PE,CL,VE,AR}_2026-12-27.html`: página de «Tendencias actuales» de cada país (`geo=<país>&hl=es-419&hours=24`).
- `trends_rss_{CO,PE,CL,VE,AR}_2026-12-27.xml`: RSS de Google Trends de cada país (`geo=<país>`).
