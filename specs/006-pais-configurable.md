# 006 · País configurable

## Estado

Implementada (2026-12-27). Aprobada el 2026-12-26.
Ajuste del 31 de diciembre de 2026 (México): Implementado (2026-12-31). Aprobado por la responsable el 2026-12-31.

## Problema

El bot solo muestra tendencias de Colombia.
Una persona que vive en otro país no puede usarlo para saber de qué se habla donde está su negocio.

## Objetivo

La persona escribe el código de su país en `.env` y el bot muestra las tendencias de ese país, con las mismas reglas de costo de hoy.

Base de la decisión: el borrador de la responsable y la ronda de preguntas de producto del 2026-12-26.

## Fuera de alcance

- Elegir el país desde Telegram.
- Ver varios países a la vez.
- Cambiar el idioma de los textos.
- Cambiar la zona horaria de la fecha: sigue en hora de Bogotá.
- Agregar países fuera de la lista admitida (CO, PE, CL, VE, AR y MX).
- Comprobar de forma automática que Google Noticias tiene edición para cada país: Google responde 429 a las peticiones automáticas, y el bot nunca consulta Google Noticias.

## Evidencia previa

Se validó el 2026-12-26 con el adaptador actual (`google_trends.download`, `parse_trending_page` y `parse_trends_rss`).
Fueron peticiones una tras otra, sin cambiar el user-agent.

| País | Tendencias en la página | Con categoría de Google | Elementos del RSS |
|---|---|---|---|
| CO | 72 | 65 (90,3 %) | 10 |
| PE | 62 | 59 (95,2 %) | 10 |
| CL | 72 | 66 (91,7 %) | 10 |
| VE | 41 | 39 (95,1 %) | 10 |
| AR | 123 | 105 (85,4 %) | 10 |

Los 5 países traen el bloque `ds:0` con categorías y se leen sin cambios en el adaptador.

## Ejemplo de respuesta

Con `PAIS=PE`, la persona escribe `/start`:

```
¡Hola! 👋 Te cuento de qué habla Perú hoy, según lo que más se busca en Google …
```

Resumen:

```
📅 Tendencias de Perú del 16 de enero de 2027
…(resumen igual que en la spec 002)
```

## Criterios de aceptación

"Código de país" es el valor de `PAIS` sin espacios al inicio o al final y en mayúsculas.
Países admitidos y su nombre visible: CO Colombia, PE Perú, CL Chile, VE Venezuela, AR Argentina, MX México.

### C1: País por defecto

- **Dado** un `.env` sin la línea `PAIS`
- **Cuando** el bot arma las peticiones de las tendencias
- **Entonces** la página y el RSS usan `geo=CO`, igual que hoy.

### C1b: `PAIS` vacío

- **Dado** un `.env` con la línea `PAIS=` sin valor, o solo con espacios
- **Cuando** se arranca el bot
- **Entonces** el bot usa Colombia, igual que en C1, y no muestra error.

### C2: País configurado

- **Dado** `PAIS=PE` en `.env`, también escrito `pe`, ` PE ` o `"PE"`
- **Cuando** el bot arma las dos peticiones a Google
- **Entonces** la página usa `https://trends.google.com/trending?geo=PE&hl=es-419&hours=24` y el RSS usa `https://trends.google.com/trending/rss?geo=PE`.
- **Y** ninguna de las dos peticiones contiene `geo=CO`.
- **Y** las dos direcciones se arman en el adaptador de Google (`adapters/google_trends.py`) a partir del código de país.

### C3: País no admitido

- **Dado** `PAIS=XX`, `PAIS=COL`, `PAIS=Peru` o `PAIS=12`
- **Cuando** se arranca el bot
- **Entonces** el bot se detiene antes de llamar a Telegram y a Google.
- **Y** muestra en la consola un mensaje en español con los valores admitidos (CO, PE, CL, VE, AR y MX) y un ejemplo: `PAIS=PE`.
- **Y** el mensaje no muestra el token.

### C4: Caché por país

- **Dado** que hoy ya se consultó Colombia
- **Cuando** la persona cambia a `PAIS=PE`, arranca el bot y pide el resumen ese mismo día
- **Entonces** el bot hace 2 consultas para Perú (página y RSS) y muestra tendencias de Perú, no de Colombia.
- **Y** si vuelve a pedir el resumen ese día, no consulta de nuevo.
- **Y** si vuelve a `PAIS=CO` ese mismo día, usa la caché de Colombia sin consultar.

### C5: País visible en la fecha

- **Dado** tendencias de Perú
- **Cuando** se envía el resumen, el detalle de una categoría (spec 004), «ver otras» o el detalle de una tendencia (spec 005)
- **Entonces** la línea de fecha dice el país, por ejemplo «📅 Tendencias de Perú del 16 de enero de 2027».
- **Y** con Colombia dice «📅 Tendencias de Colombia del …».
- **Y** con México dice «📅 Tendencias de México del 16 de enero de 2027».

Nota: este cambio toca pruebas existentes que comprueban «📅 Tendencias del …». Modificarlas necesita la aprobación explícita de la responsable (AGENTS.md §3). Aprobar esta especificación cuenta como esa aprobación, solo para el texto de la línea de fecha.

### C5b: País visible en la bienvenida

- **Dado** `PAIS=PE`
- **Cuando** la persona escribe `/start`
- **Entonces** la bienvenida dice «Te cuento de qué habla Perú hoy…» y no menciona Colombia.
- **Y** la descripción del comando del bot en la consola no nombra un país fijo, por ejemplo «Pone a funcionar el bot de Telegram con las tendencias del país configurado».

### C6: Respuestas reales por país

- **Dado** una captura real con fecha de la página y del RSS de cada país admitido, guardada en `tests/fixtures/`
- **Cuando** el adaptador las lee
- **Entonces** cada página devuelve al menos una tendencia, y al menos una de ellas trae categoría de Google.
- **Y** cada RSS devuelve al menos un elemento.
- **Y** cada país admitido, México incluido, tiene su propia captura real de la página y del RSS, con su propia fecha de captura. La captura de MX tiene una fecha distinta a las demás y la entrega la responsable.
- **Y** una página sin el bloque `ds:0` sigue fallando con el error claro de estructura cambiada (spec 001).

### C7: Ejemplo en `.env.example`

- **Dado** el archivo `.env.example` del repositorio
- **Cuando** una persona lo copia como `.env`
- **Entonces** trae la línea `PAIS=CO`.
- **Y** la línea anterior es un comentario que dice que se cambia por el código del país y cuáles se admiten (CO, PE, CL, VE, AR y MX).

### C8: Enlace «ver más» por país

- **Dado** `PAIS=PE`
- **Cuando** se arma el detalle de una categoría (spec 004) o de una tendencia (spec 005)
- **Entonces** cada enlace «ver más» usa `hl=es-419&gl=PE&ceid=PE:es-419`.
- **Y** con `PAIS=CO` el enlace queda igual que hoy.
- **Y** con `PAIS=MX` cada enlace usa `hl=es-419&gl=MX&ceid=MX:es-419`.

### C9: Plan B solo con capturas del mismo país

- **Dado** `PAIS=PE`, la descarga de hoy falla, y hay capturas guardadas de Colombia y de Perú
- **Cuando** la persona pide el resumen
- **Entonces** el bot muestra la última captura de Perú, con el aviso ⚠️ y su fecha (spec 002).
- **Y** si solo hay capturas de Colombia, el bot responde «Hoy no tengo tendencias para mostrarte…» y no muestra datos de Colombia.
- **Y** lo mismo aplica cuando la captura de hoy tiene la estructura cambiada (spec 002, C10b).

### C10: Respuesta 429 por país

- **Dado** que hoy Google respondió 429 a la consulta de Perú
- **Cuando** la persona cambia a `PAIS=CO` ese mismo día y nadie ha consultado Colombia hoy
- **Entonces** el bot consulta Colombia.
- **Y** con `PAIS=PE` el bot no vuelve a consultar Perú ese día.

### C11: Base de datos que ya existe

- **Dado** un `data/tendencias.db` creado antes de esta especificación, sin la columna `country`, con capturas y consultas de hoy
- **Cuando** se arranca el bot con `PAIS=CO`
- **Entonces** el bot abre la base sin error y cuenta las filas viejas como de Colombia (`CO`).
- **Y** usa la caché de hoy sin consultar a Google.

### C12: Registro de consultas por país

- **Dado** consultas de hoy de Colombia y de Perú
- **Cuando** el bot registra en el log las consultas del día
- **Entonces** el total del día suma las consultas de todos los países, como mide hoy AGENTS.md §4.

## Decisiones de bajo cómputo y bajo costo

- Sigue siendo 1 consulta por fuente, por día y por país: 2 consultas por día si nadie cambia de país.
- Sin dependencias nuevas. `PAIS` se lee con el mismo código propio que lee el token (`config.py`).
- `PAIS` guarda solo el código de dos letras, no una dirección completa: son dos fuentes con parámetros distintos, y una dirección editada a mano se rompe fácil.
- La clave queda en español (`PAIS`) porque la edita una persona no técnica. Es distinta de `TELEGRAM_BOT_TOKEN`, que ya existe y no cambia.
- La caché guarda el país en una columna nueva, `country`, en las tablas de capturas y en el registro de consultas (`query_log`). Las filas que ya existen quedan como `CO`. El país no va en el nombre de la fuente, porque ese nombre ya nombra las tablas.
- Las pruebas usan capturas reales de cada país, con fecha y sin red. `capture.py --exportar` incluye el país en el nombre del archivo, por ejemplo `trends_internal_PE_2026-12-26.html`.
- Los nombres visibles de los países viven en el módulo de textos (`textos.py`).

## Restricciones de implementación

- El pull request que implemente esta especificación también actualiza AGENTS.md §1 y §4, que hoy nombran solo a Colombia y `geo=CO`.
- No se toca la zona horaria (`America/Bogota` en `bot.py` y `day_trends.py`).

## Pruebas que cambian

Con el ajuste del 31 de diciembre de 2026 (México) cambian estas pruebas existentes.
Aprobar este ajuste cuenta como la aprobación de la responsable para cambiarlas (AGENTS.md §3):

- `tests/test_config.py::test_the_supported_countries_are_the_five_of_the_spec`: la tupla esperada pasa a 6 países y la prueba se renombra con «six».
- `tests/test_country_fixtures.py::test_each_country_page_has_trends_and_some_with_google_category`: se suma MX, con la fecha de captura de cada país.
- `tests/test_country_fixtures.py::test_each_country_rss_has_at_least_one_item`: se suma MX, con la fecha de captura de cada país.
- `tests/test_messages_country.py::test_c8_every_see_more_link_of_the_detail_uses_the_country`: se suma MX al parametrize.

## Preguntas abiertas

Ninguna.

El 2026-12-26 la responsable revisó a mano, en un navegador, que Google Noticias abre la edición de cada país:

- `https://news.google.com/search?q=futbol&hl=es-419&gl=CO&ceid=CO:es-419`
- `https://news.google.com/search?q=futbol&hl=es-419&gl=PE&ceid=PE:es-419`
- `https://news.google.com/search?q=futbol&hl=es-419&gl=CL&ceid=CL:es-419`
- `https://news.google.com/search?q=futbol&hl=es-419&gl=VE&ceid=VE:es-419`
- `https://news.google.com/search?q=futbol&hl=es-419&gl=AR&ceid=AR:es-419`

Los 5 enlaces abren la edición del país.
