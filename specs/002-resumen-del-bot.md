# 002 · Resumen del bot por categorías

## Estado

Implementada (2026-12-16). Aprobada el 2026-12-07.

## Problema

Hoy la PoC sabe traer y clasificar las tendencias de Colombia, pero nadie las puede leer: solo quedan en un log.
Una persona sin experiencia técnica quiere saber, desde Telegram, de qué habla Colombia hoy, sin instalar nada más.

## Objetivo

La persona escribe al bot en Telegram y recibe un resumen corto con las tendencias de las últimas 24 horas en 4 categorías: Noticias y política, Deportes, Entretenimiento, y Ciencia y tecnología.
Las tendencias de otros temas se cuentan en el resumen y se muestran si la persona escribe "ver otras".
El bot corre en el computador de una persona, sin costo, con 2 consultas a Google por día como máximo.

Base de la decisión: spec 001 (opción B adoptada el 2026-12-07) y la ronda de preguntas de producto del 2026-12-07.

## Fuera de alcance

- El detalle de una categoría, los titulares del RSS y el enlace "ver más" a Google Noticias: van en una spec siguiente.
- Cualquier despliegue en un servidor o webhook.
- Guardar datos de las personas (nombre, mensajes o identificador más allá de responder el mensaje).
- Restringir quién usa el bot: cualquiera con el enlace puede escribirle.
- Mensajes programados o enviados sin que la persona escriba.

## Ejemplo de respuesta

```
📅 Tendencias del 7 de diciembre de 2026

📰 Noticias y política (25)
• término 1 (200 mil+)
• término 2 (50 mil+)
• …hasta 5

⚽ Deportes (46)
• …

🎬 Entretenimiento (11)
• …

🔬 Ciencia y tecnología (2)
• …

🗂️ Otros (27). Escribe «ver otras» para verlas.
```

Los textos exactos viven en `src/tendencias_bot/textos.py` (sección 8 de `AGENTS.md`); el ejemplo muestra la forma, no la redacción final.

## Criterios de aceptación

### C1: Bienvenida

- **Dado** una persona que abre el bot
- **Cuando** envía `/start`
- **Entonces** el bot responde con un saludo que explica qué hace y muestra un botón "Tendencias de hoy".

### C2: Resumen por categorías

- **Dado** las tendencias del día guardadas (fixture real `trends_internal_2026-12-02.html`)
- **Cuando** la persona envía cualquier texto distinto de `/start` y "ver otras" (incluido el botón "Tendencias de hoy")
- **Entonces** recibe las 4 categorías en este orden: Noticias y política, Deportes, Entretenimiento, Ciencia y tecnología; cada una con su emoji, el total de tendencias que tiene y como máximo 5 términos, los de mayor volumen.

### C3: Empates y categorías vacías

- **Dado** varias tendencias con el mismo volumen en el límite del top 5, y una categoría sin tendencias
- **Cuando** se arma el resumen
- **Entonces** entre empatadas se conserva el orden en que las trae Google, y la categoría vacía aparece con el texto "sin tendencias hoy".

### C4: Línea de Otros

- **Dado** tendencias que caen en Otros y tendencias sin categoría
- **Cuando** se arma el resumen
- **Entonces** al final aparece una línea con el total de Otros y la instrucción "Escribe «ver otras» para verlas"; las tendencias sin categoría no se cuentan en Otros ni en ninguna categoría y su número queda en el log (C8 de la spec 001). Si no hay ninguna tendencia en Otros, esa línea no aparece.

### C5: Ver otras

- **Dado** el resumen del día con tendencias en Otros
- **Cuando** la persona escribe "ver otras", "Ver otras", "VER OTRAS" o "ver otras " con espacios
- **Entonces** recibe la lista de las tendencias de Otros, de mayor a menor volumen, con su volumen; si no hay ninguna, recibe un texto que lo dice.

### C6: Límite de Telegram

- **Dado** una lista de Otros que no cabe en 4096 caracteres
- **Cuando** se arma la respuesta de "ver otras"
- **Entonces** se cortan las últimas tendencias y se agrega "…y N más"; el mensaje nunca pasa de 4096 caracteres.

### C7: Volumen redondeado

- **Dado** tendencias con volumen 100, 1000, 20000, 200000, 1000000, 2000000 y sin volumen
- **Cuando** se muestran
- **Entonces** se leen "100+", "1 mil+", "20 mil+", "200 mil+", "1 millón+", "2 millones+" y, sin volumen, solo el término.

### C8: Fecha siempre visible

- **Dado** tendencias capturadas hoy
- **Cuando** se envía el resumen o "ver otras"
- **Entonces** la primera línea es "📅 Tendencias del {fecha}", con la fecha en español (por ejemplo, "7 de diciembre de 2026") en hora de Bogotá.

### C9: Aviso de datos viejos

- **Dado** que la consulta de hoy a Google falló (error de red, tiempo agotado o 429) y hay una captura de un día anterior
- **Cuando** la persona pide el resumen
- **Entonces** antes de la fecha aparece "⚠️ Google no pudo entregar las tendencias de hoy. Te muestro las del {fecha}." y el resumen usa la captura guardada.

### C10: Sin datos

- **Dado** que la consulta falló y no hay ninguna captura guardada que se pueda leer
- **Cuando** la persona pide el resumen o "ver otras"
- **Entonces** recibe un mensaje claro de que hoy no hay tendencias, sin detalles técnicos.

### C10b: Estructura cambiada

- **Dado** que la página de tendencias capturada hoy cambió de estructura y no se puede leer
- **Cuando** la persona pide el resumen
- **Entonces** el bot usa la captura más reciente que sí se puede leer, muestra el aviso ⚠️ con la fecha de esa captura y deja en el log que la estructura cambió y de qué fecha es la captura usada; no hace peticiones extra a Google. Solo si ninguna captura guardada se puede leer, aplica C10.

### C11: Una consulta por fuente y por día

- **Dado** que hoy ya se consultó Google (con éxito o con fallo)
- **Cuando** otra persona, o la misma, pide el resumen ese día
- **Entonces** no se hace ninguna petición a Google y se usa lo guardado; la primera petición del día dispara las 2 consultas (página de tendencias y RSS), una tras otra.

### C12: Llamadas constantes por mensaje

- **Dado** un mensaje recibido
- **Cuando** el bot lo atiende
- **Entonces** hace 1 llamada a `sendMessage`, más las 2 consultas a Google solo si es la primera petición del día; `getUpdates` se pide con `limit=1`, así que nunca hay peticiones dentro de un bucle de actualizaciones.

### C13: Token protegido

- **Dado** `.env` sin `TELEGRAM_BOT_TOKEN`, o con un token que Telegram rechaza
- **Cuando** se arranca el bot
- **Entonces** el bot se detiene con un mensaje claro que dice qué revisar, y ni ese mensaje ni el log contienen el token.

### C14: Errores de Telegram

- **Dado** que Telegram no responde o responde con error al pedir mensajes o al enviar uno
- **Cuando** ocurre
- **Entonces** el bot reintenta como máximo 2 veces con espera creciente, registra el error sin el token y sigue atendiendo; nunca se cae por un mensaje que no pudo enviar.

### C15: Medición

- **Dado** un día de uso
- **Cuando** el bot responde mensajes
- **Entonces** el log registra cuántas consultas a Google se hicieron ese día y cuántos mensajes respondió.

## Decisiones de bajo cómputo y bajo costo

- Google: 2 consultas por día como máximo (página de tendencias y RSS), compartidas por todas las personas; la caché es la tabla de capturas de SQLite de la spec 001.
- Telegram: sondeo con `getUpdates` (long polling, `timeout=30`) solo para el computador personal (sección 4 de `AGENTS.md`); cada petición lleva tiempo de espera máximo.
- Sin dependencias nuevas: `urllib`, `json` y `sqlite3` de la biblioteca estándar; `.env` se lee con código propio de pocas líneas.
- El comando de captura de la spec 001 se queda como herramienta manual y para exportar fixtures; usa la misma lógica de "tendencias del día" que el bot.
- Solo se usa `TELEGRAM_BOT_TOKEN`. El token secreto (`TELEGRAM_SECRET_TOKEN`) es solo para webhooks y no se mezcla con `getUpdates`; vuelve con la spec del despliegue.
- Excepción aprobada el 2026-12-07: las respuestas de Telegram (`*_doc_*.json`) siguen la documentación oficial porque el bot aún no existe; se reemplazan por capturas reales después. Cerrada el 2026-12-27: se reemplazaron por capturas reales anonimizadas (`tests/fixtures/telegram_*_2026-12-27.json`).
- Las pruebas usan respuestas reales guardadas de Google (spec 001) y de Telegram, sin token y con fecha de captura.

## Preguntas abiertas

Ninguna.
