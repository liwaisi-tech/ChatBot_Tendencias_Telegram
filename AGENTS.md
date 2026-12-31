# Reglas para agentes de código

Este archivo es la única fuente de reglas para cualquier agente (Claude Code, Antigravity u otro).
`CLAUDE.md` solo lo importa. No copies estas reglas en otro lado.
"La responsable" es la dueña del repositorio: ella aprueba especificaciones, dependencias y excepciones.

## 1. Qué es este repositorio y en qué fase está

Es un bot de Telegram que cuenta de qué habla un país hoy (Colombia por defecto), a partir de las tendencias de búsqueda de Google Trends de las últimas 24 horas.
Funcionalidad 1: un resumen corto por categorías: Noticias y política, Deportes, Entretenimiento, y Ciencia y tecnología.
Funcionalidad 2: el detalle de una categoría, solo si la persona lo pide.
Corre gratis en el computador de una persona (localhost, sin Docker).
El país se elige con `PAIS` en `.env`: CO (por defecto), PE, CL, VE, AR o MX.
Lo van a usar personas que nunca han programado: el código y las reglas deben leerse sin experiencia previa.

**Fase actual: las dos funcionalidades están implementadas y corren en un computador personal: el resumen (spec 002) y el detalle de una categoría (spec 004). También se puede pedir una sola tendencia por su nombre (spec 005). El bot ignora los mensajes que llegan mientras está apagado (spec 003). El país es configurable con `PAIS` en `.env` (spec 006). La persona puede escribir «ideas» y recibir tendencias útiles para su negocio, que se escribe con `RUBRO` en `.env` (spec 007). La persona también puede pedir ideas de temas concretos, por ejemplo «ideas comida, deportes», y escribir «temas» para ver la lista de temas (spec 007-mejora). Sigue preparar la sesión con principiantes y revisar los términos de uso antes de publicar.**

Fuente de datos (decisión de la spec 001, 2026-12-07: opción B):
- Opción B, en uso: página de "Tendencias actuales" de Google Trends (`https://trends.google.com/trending?geo=CO&hl=es-419&hours=24`, con el código de `PAIS` en `geo`), que trae las tendencias dentro del HTML, en el bloque `ds:0`, con la categoría de Google. No está documentada y puede cambiar. El servicio batchexecute `i0OFE` ya no responde (permiso negado desde noviembre de 2026).
- RSS de Google Trends: trae titulares, sin categoría, y solo de unas 10 tendencias por día. El detalle los usa solo si son del mismo día que la página.
- Enlace «ver más» del detalle: búsqueda en Google Noticias del país configurado armada con el término. La abre la persona; el bot no la consulta.
- Opción A, respaldo sin probar: secciones de Google Noticias del país por RSS, cruzadas con las tendencias. Solo entra si la opción B deja de funcionar.

Fuera de alcance por ahora: cualquier despliegue en un servidor.

## 2. Comandos

- Instalar dependencias: `uv sync`
- Correr todas las pruebas: `uv run pytest`
- Correr una sola prueba: `uv run pytest tests/test_archivo.py::test_nombre`
- Revisar estilo: `uv run ruff check`
- Dar formato: `uv run ruff format`

## 3. Forma de trabajo: especificación, pruebas, código (SDD + TDD)

Especificación:
- Toda funcionalidad empieza con una especificación en `specs/NNN-nombre.md`, hecha con `specs/_plantilla.md`.
- Puedes redactar la especificación, pero no escribes código hasta que la responsable la marque como **Aprobada**.
- Cada criterio de aceptación tiene al menos una prueba.

TDD obligatorio:
1. Escribe la prueba y muestra la salida fallando.
2. Implementa lo mínimo para que pase.
3. Corre la suite completa.
4. Refactoriza solo con todo en verde.

Pruebas:
- Prohibido modificar, borrar, saltar o debilitar una prueba existente para que pase, salvo que la responsable lo apruebe o lo indique explícitamente en la sesión.
- Prohibido mockear la unidad que se prueba. Solo se simulan dependencias externas: Google, Telegram, la red.
- Prohibidas las pruebas sin aserciones reales.
- Las pruebas nunca usan la red.
- Usa respuestas reales guardadas en `tests/fixtures/`, cada una con su fecha de captura.

Git:
- Una rama por especificación. Nunca trabajes en `main`.
- Commits pequeños. La prueba va en un commit antes del código que la hace pasar.
- Cada cambio termina en un pull request que nombra su especificación.
- Nunca hagas merge.

Alcance:
- Cambia solo lo que pide la especificación.
- Si ves otro problema, repórtalo al final sin arreglarlo.

Pregunta antes de:
- Tomar una decisión de producto o de alcance.
- Agregar una dependencia.
- Romper cualquier regla de este archivo.

## 4. Bajo cómputo y bajo costo

Costo:
- El costo de operación es cero.
- Sin APIs de pago.
- Sin claves aparte del token de Telegram.
- Sin llamadas a modelos de IA mientras el bot corre: la clasificación y el resumen son código determinista.

Consultas a Google:
- Una consulta por fuente y por día, compartida por todas las personas.
- Hoy son 2 consultas por día y por país configurado (`PAIS`): la página de tendencias de Google Trends y el RSS de Google Trends, con `geo` igual al código del país.
- Si la opción B se descarta, se deja de consultar la página de tendencias y entra la opción A: RSS de Google Trends más 4 secciones de Google Noticias, 5 consultas por día.
- Las consultas van una tras otra, nunca en paralelo.
- La primera pregunta del día dispara la descarga, solo si nadie consultó antes ese día. Si nadie pregunta, no se consulta nada.
- Cada respuesta se guarda en SQLite, una tabla por fuente con la columna `country`, y sirve de caché por 24 horas para ese país.
- Prohibidos los procesos programados (cron) y el sondeo periódico para traer datos.

Telegram:
- El sondeo (`getUpdates`) solo se permite para correr el bot en un computador personal.
- Cualquier despliegue en un servidor se define en su propia especificación.

Red:
- El número de llamadas por mensaje recibido es constante.
- Prohibido hacer peticiones dentro de bucles.
- Toda petición lleva un tiempo de espera máximo.
- Reintentos acotados: máximo 2, con espera creciente.
- Si Google responde 429 (demasiadas peticiones), no se reintenta ese día y se usa la última respuesta guardada.

Límites de Google:
- Prohibido evadirlos: nada de cambiar el user-agent, usar proxies ni hacer peticiones en paralelo.
- Prohibidos los navegadores automatizados (Playwright, Selenium o similares): son pesados y difíciles de instalar en un computador no técnico.

Dependencias y almacenamiento:
- Prefiere la biblioteca estándar de Python.
- Cada dependencia nueva se justifica (qué evita escribir y cuánto pesa) y se pregunta antes.
- Guarda datos en archivos locales (JSON o SQLite). Nada de Redis, Postgres ni servicios externos en esta fase.

Respuestas del bot:
- Solo texto con emojis.
- Cortas, pero con toda la información que la persona necesita para entender.
- Primero el resumen. El detalle, solo si la persona lo pide.

Medición:
- Registra en el log cuántas consultas externas se hacen por día, para mostrar en la sesión que el bot gasta poco.

## 5. La fuente de datos es frágil

- Toda la lectura de Google vive en un solo módulo adaptador.
- El resto del código recibe datos ya validados, por ejemplo una `Trend` con término y categorías.
- Si cambia la estructura de la respuesta, el adaptador falla con un error claro.
- Nunca asignes "Otro" en silencio cuando falta un campo: "Google dijo Otro" y "no encontré la categoría" son casos distintos.
- Una prueba de contrato compara el adaptador contra respuestas reales guardadas.
- Plan B: si la consulta falla, el bot usa la última respuesta guardada y le dice a la persona de qué fecha es.
- Antes de publicar el bot, se revisan los términos de uso de cada fuente.

## 6. Arquitectura simple

Tres partes:
- Dominio: categorías y resumen. No toca la red.
- Adaptadores: Google y Telegram.
- Arranque del bot.

Reglas:
- El dominio no importa nada de los adaptadores.
- Máximo 300 líneas por archivo. Funciones cortas.
- Sin abstracciones "por si acaso": construye solo lo que pide la especificación.
- Todos los imports van al inicio del archivo.
- Nombres de variables y funciones en inglés. Los textos que ve la persona van en español (sección 8).

## 7. Secretos: la regla del token

- El token de Telegram solo vive en `.env`, que Git ignora.
- `.env.example` nunca tiene valores reales.
- Prohibido imprimir, registrar en logs o mostrar el token.
- Nunca le pidas a una persona que pegue su token en la conversación: lo pega directamente en `.env`.
- Si un token aparece en un diff, en un log o en un commit, detente y avisa.

## 8. Textos para las personas

- Todo texto que ve la persona usuaria vive en un solo módulo de textos.
- Español de Colombia, sin anglicismos, claro para quien no es técnico.

## 9. Sin código legado

- Cuando algo reemplaza a otra cosa, borra lo viejo en el mismo cambio.
- Prohibido dejar copias con sufijos (`_v2`, `_old`), código comentado, banderas "por si acaso" o "TODO: borrar después".

## 10. Definición de terminado

Un cambio está terminado cuando:
- [ ] Hubo una prueba fallando antes del código.
- [ ] `uv run pytest` pasa.
- [ ] `uv run ruff check` pasa.
- [ ] Ningún archivo pasa de 300 líneas.
- [ ] No hay peticiones en bucles ni consultas extra a Google.
- [ ] No hay secretos en el diff.
- [ ] La especificación quedó marcada como **Implementada**.

Al terminar, reporta qué verificaste y con qué comando.
No digas "listo" sin esa evidencia.
