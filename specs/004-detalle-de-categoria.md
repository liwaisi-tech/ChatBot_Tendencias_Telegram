# 004 · Detalle de una categoría

## Estado

Implementada (2026-12-17). Aprobada el 2026-12-17.

## Problema

El resumen muestra solo las 5 tendencias de más volumen de cada categoría, sin contexto.
La persona ve un término como "susana muhamad" y no sabe por qué es tendencia ni dónde leer más.

## Objetivo

Después del resumen, la persona puede pedir el detalle de una categoría con un botón o escribiendo su nombre.
El detalle muestra las 10 tendencias de más volumen de esa categoría, con un titular cuando Google lo trae y un enlace «ver más» a Google Noticias Colombia.
No agrega consultas a Google: usa las 2 capturas del día que ya hace el bot.

Base de la decisión: ronda de preguntas de producto del 2026-12-17 con la responsable.

## Fuera de alcance

- Imágenes de las noticias.
- Más de un titular por tendencia.
- Botones dentro del mensaje (botones "inline" con respuesta de Telegram): se usan solo los botones del teclado.
- Cambiar cómo funciona "ver otras" escrito (spec 002, C5).
- Revisar los términos de uso de Google Noticias: se hace antes de publicar el bot (AGENTS.md, sección 5).

## Ejemplo de respuesta

Final del resumen (lo demás igual que en la spec 002):

```
👇 ¿Quieres conocer el detalle de una categoría? Toca la que quieras ver, o «Cancelar» si no.
```

Teclado: `📰 Noticias y política` · `⚽ Deportes` · `🎬 Entretenimiento` · `🔬 Ciencia y tecnología` · `Ver otras` · `Cancelar`.

Detalle (lo subrayado es un enlace que se puede tocar):

```
📅 Tendencias del 2 de diciembre de 2026

⚽ Deportes (68)
• atlético nacional - santa fe (2 mil+)
  📰 Nacional - Santa Fe: fecha, horario, canal, TV y cómo seguir online el partido de los cuadrangulares de la Lig — AS Colombia
  🔎 ver más
• paranaense - são paulo (200+)
  🔎 ver más
…y 58 más
```

## Criterios de aceptación

"Categoría" es una de las 4 del resumen: Noticias y política, Deportes, Entretenimiento, Ciencia y tecnología.
"Nombre escrito" es el nombre completo de la categoría o su primera palabra ("noticias", "deportes", "entretenimiento", "ciencia"), sin importar mayúsculas, acentos, espacios al inicio o al final, ni el emoji del botón.

### C1: Invitación y teclado de categorías

- **Dado** tendencias del día guardadas
- **Cuando** la persona recibe el resumen
- **Entonces** el resumen termina con el texto de invitación y el mensaje trae un teclado con 6 botones: las 4 categorías con su emoji, "Ver otras" y "Cancelar".
- **Y** la respuesta a `/start` sigue trayendo solo el botón "Tendencias de hoy".

### C2: Pedir el detalle

- **Dado** tendencias del día guardadas
- **Cuando** la persona toca "⚽ Deportes" o escribe "deportes", "DEPORTES" o " Deportes "
- **Entonces** recibe el detalle de Deportes.
- **Y** "ciencia y tecnologia" sin tilde, "ciencia" y "🔬 Ciencia y tecnología" llevan al detalle de Ciencia y tecnología.
- **Y** un texto que solo contiene el nombre dentro de una frase ("quiero deportes") recibe el resumen, como cualquier texto no reconocido (spec 002, C2).

### C3: Diez tendencias

- **Dado** una categoría con más de 10 tendencias (Deportes tiene 68 en la captura del 2 de diciembre)
- **Cuando** se arma el detalle
- **Entonces** muestra las 10 de más volumen, en el mismo orden y con el mismo volumen redondeado que el resumen, y termina con "…y N más", con N igual a las que faltan.
- **Y** una categoría con 10 o menos las muestra todas, sin "…y N más".
- **Y** una categoría sin tendencias muestra "sin tendencias hoy".

### C4: Titular

- **Dado** una tendencia que también está en el RSS de Google Trends con titulares
- **Cuando** aparece en el detalle
- **Entonces** debajo va el primer titular con su fuente: "📰 {titular} — {fuente}".
- **Y** si el titular termina en " | {fuente}", ese final se quita para no repetir la fuente.
- **Y** si el titular no trae fuente, va solo el titular.
- **Y** una tendencia sin titulares no lleva línea de titular.

### C5: Enlace «ver más»

- **Dado** cualquier tendencia del detalle
- **Cuando** aparece en el detalle
- **Entonces** lleva "🔎 ver más", que se puede tocar y abre `https://news.google.com/search?q={término}&hl=es-419&gl=CO&ceid=CO:es-419` con el término codificado para una dirección web.
- **Y** un término o titular con `<`, `>`, `&` o comillas se muestra tal cual y no rompe el formato del mensaje.
- **Y** el bot no visita ese enlace: lo abre la persona.

### C6: Fecha y aviso de datos viejos

- **Dado** que las tendencias guardadas son de un día anterior (spec 002, C9)
- **Cuando** la persona pide un detalle
- **Entonces** el detalle lleva la misma línea de fecha y el mismo aviso ⚠️ que el resumen.

### C7: Sin teclado después del detalle

- **Dado** el teclado de categorías en pantalla
- **Cuando** la persona pide un detalle o "Ver otras"
- **Entonces** la respuesta quita el teclado y la persona escribe lo que quiera; cualquier texto no reconocido vuelve a traer el resumen con el teclado.

### C8: Cancelar

- **Dado** el teclado de categorías en pantalla
- **Cuando** la persona toca "Cancelar" o escribe "cancelar"
- **Entonces** el bot responde "Listo 👍", quita el teclado y no consulta a Google.

### C9: RSS que no se puede leer

- **Dado** que la captura del RSS de hoy falló, no existe o cambió de estructura
- **Cuando** la persona pide un detalle
- **Entonces** recibe el detalle sin titulares, con sus enlaces «ver más»; el log dice que no se pudieron leer los titulares; no se hace ninguna petición extra a Google.

### C10: Llamadas y tamaño constantes

- **Dado** un mensaje que pide un detalle, "Ver otras" o "Cancelar"
- **Cuando** el bot lo atiende
- **Entonces** hace 1 llamada a `sendMessage` y ninguna consulta a Google aparte de las 2 del día (spec 002, C11).
- **Y** el detalle nunca pasa de 4096 caracteres; si no cabe, se quitan tendencias del final y se ajusta "…y N más".

## Decisiones de bajo cómputo y bajo costo

- Consultas a Google: las mismas 2 por día de la spec 002. El RSS ya se descarga y se guarda; ahora también se lee.
- Los titulares salen de la captura del RSS del día, cruzada por término con la página de tendencias (`domain/headlines.py`, que ya existe). El RSS trae solo unas 10 tendencias por día, así que la mayoría de las tendencias del detalle no tendrán titular; todas tienen «ver más».
- El enlace a Google Noticias se arma con texto; el bot no lo consulta.
- Los mensajes de detalle se envían con el formato HTML de Telegram (`parse_mode`), para que «ver más» se pueda tocar. Términos y titulares se escapan con `html.escape` de la biblioteca estándar.
- Sin dependencias nuevas.

## Preguntas abiertas

- Ninguna.
