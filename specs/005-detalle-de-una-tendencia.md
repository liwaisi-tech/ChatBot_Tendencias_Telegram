# 005 · Detalle de una tendencia

## Estado

Implementada (2026-12-21). Aprobada el 2026-12-21.

## Problema

En «ver otras» la persona ve términos como "manifestación" o "temblor hoy" sin contexto.
Si escribe uno de esos términos para saber más, el bot le responde con el resumen completo, y la persona no encuentra dónde leer sobre esa tendencia.

## Objetivo

La persona escribe el nombre de cualquier tendencia del día y recibe esa tendencia sola, con el titular cuando Google lo trae y el enlace «ver más» a Google Noticias Colombia, igual que en el detalle de una categoría (spec 004).
Si lo escrito no es una tendencia del día, el bot se lo dice y le muestra el resumen.
No agrega consultas a Google: usa las 2 capturas del día que ya hace el bot.

Base de la decisión: ronda de preguntas de producto del 2026-12-21 con la responsable.

## Fuera de alcance

- Buscar por una parte del nombre ("dolar" no encuentra "dólar estadounidense").
- Elegir la tendencia por un número de la lista.
- Mostrar las búsquedas relacionadas que trae la página de Google (posición 9 de cada fila de `ds:0`).
- Recordar qué lista vio cada persona: el bot sigue sin guardar nada por chat.
- Botones dentro del mensaje (botones "inline").
- Cambiar el detalle de categoría (spec 004).

## Ejemplo de respuesta

Final de «ver otras» (lo demás igual que en la spec 002):

```
• resultado loterias (100+)

✍️ Escribe el nombre de una tendencia para ver de qué se trata.
```

La persona escribe `Manifestacion` (lo subrayado es un enlace que se puede tocar):

```
📅 Tendencias del 21 de diciembre de 2026

• manifestación (10 mil+)
  🔎 ver más
```

La persona escribe `hola`:

```
🤔 No encontré «hola» entre las tendencias de hoy. Este es el resumen:

📅 Tendencias del 21 de diciembre de 2026
…(resumen igual que en la spec 002 y la 004)
```

## Criterios de aceptación

"Nombre normalizado" es el texto en minúsculas, sin tildes, sin espacios al inicio o al final y sin emojis ni símbolos al inicio: la misma regla que usan los nombres de categoría (spec 004). Un emoji al final no se quita: «manifestación 🔥» no coincide.
Una tendencia "coincide" cuando su término normalizado es igual al texto normalizado.

### C1: Invitación en «ver otras»

- **Dado** tendencias del día con al menos una en Otros
- **Cuando** la persona escribe «ver otras»
- **Entonces** la lista termina con una línea en blanco y "✍️ Escribe el nombre de una tendencia para ver de qué se trata."
- **Y** si la lista se recorta para no pasar de 4096 caracteres, la invitación va después de "…y N más" y el mensaje completo, con la invitación, no pasa de 4096.
- **Y** si no hay tendencias en Otros, el mensaje dice "Hoy no hay tendencias de otros temas." sin invitación.

### C2: Pedir una tendencia por su nombre

- **Dado** tendencias del día que incluyen "manifestación"
- **Cuando** la persona escribe "manifestación", "Manifestacion", "MANIFESTACIÓN" o " manifestación "
- **Entonces** recibe el detalle de esa tendencia.
- **Y** funciona con tendencias de cualquier categoría, no solo de Otros (por ejemplo "chelsea - aston villa", de Deportes).
- **Y** un texto que solo contiene el nombre dentro de una frase ("qué pasó con manifestación") no coincide (C6).

### C3: Contenido del detalle

- **Dado** una tendencia que coincide
- **Cuando** se arma el detalle
- **Entonces** el mensaje tiene la línea de fecha, una línea en blanco y el bloque de la tendencia igual al de la spec 004: "• {término} ({volumen})", el titular con su fuente si lo hay (spec 004, C4) y "🔎 ver más" con el enlace a Google Noticias (spec 004, C5).
- **Y** una tendencia sin titular muestra solo la línea del término y «ver más».
- **Y** un término con `<`, `>`, `&` o comillas se muestra tal cual y no rompe el formato.

### C4: Dos tendencias con el mismo nombre normalizado

- **Dado** dos tendencias cuyo término normalizado es igual (por ejemplo "médico" y "medico")
- **Cuando** la persona escribe "medico"
- **Entonces** recibe solo la de más volumen; si empatan, la que Google puso primero.

### C5: Qué gana cuando un texto sirve para varias cosas

- **Dado** una tendencia cuyo término normalizado es "deportes", "cancelar" o "ver otras"
- **Cuando** la persona escribe ese texto
- **Entonces** el bot responde como antes: detalle de la categoría, "Listo 👍" o la lista de Otros.
- **Y** el orden es: `/start`, «cancelar», «ver otras», nombre de categoría, nombre de tendencia, «Tendencias de hoy», no encontrada.

### C6: Texto que no es una tendencia

- **Dado** tendencias del día guardadas
- **Cuando** la persona escribe un texto que no es un comando, ni una categoría, ni una tendencia, ni «Tendencias de hoy» (por ejemplo "hola")
- **Entonces** recibe un solo mensaje que empieza con "🤔 No encontré «hola» entre las tendencias de hoy. Este es el resumen:", una línea en blanco y el resumen completo, con el teclado de categorías.
- **Y** si lo escrito pasa de 60 caracteres, en el aviso se muestran los primeros 60 seguidos de "…".
- **Y** el mensaje completo no pasa de 4096 caracteres.

### C7: «Tendencias de hoy» sigue trayendo el resumen

- **Dado** el botón "Tendencias de hoy" de `/start`
- **Cuando** la persona lo toca o escribe "tendencias de hoy"
- **Entonces** recibe el resumen sin el aviso de C6, con el teclado de categorías (spec 002, C2).

### C8: Sin teclado después del detalle

- **Dado** el teclado de categorías en pantalla
- **Cuando** la persona pide el detalle de una tendencia
- **Entonces** la respuesta quita el teclado, como el detalle de categoría (spec 004, C7).

### C9: Fecha y aviso de datos viejos

- **Dado** que las tendencias guardadas son de un día anterior (spec 002, C9)
- **Cuando** la persona pide el detalle de una tendencia o recibe el aviso de C6
- **Entonces** el mensaje lleva la misma línea de fecha y el mismo aviso ⚠️ que el resumen.
- **Y** la búsqueda se hace sobre esas tendencias guardadas.

### C10: Llamadas constantes

- **Dado** un mensaje que pide una tendencia o que no coincide con nada
- **Cuando** el bot lo atiende
- **Entonces** hace 1 llamada a `sendMessage` y ninguna consulta a Google aparte de las 2 del día (spec 002, C11).

## Decisiones de bajo cómputo y bajo costo

- Consultas a Google: las mismas 2 por día de la spec 002. La búsqueda se hace sobre las tendencias ya guardadas (unas 130 por día), en memoria.
- El enlace a Google Noticias se arma con texto, igual que en la spec 004; el bot no lo consulta.
- El detalle de tendencia se envía con formato HTML, como el detalle de categoría.
- Sin dependencias nuevas.

## Preguntas abiertas

- Ninguna.
- Resuelta el 2026-12-21: la responsable aprobó ajustar 3 pruebas existentes que comprobaban el comportamiento anterior de las specs 002 (C2) y 004 (C2):
  - `tests/test_bot.py::test_any_other_text_gets_the_summary_with_its_date_line` (ahora lleva el aviso de C6).
  - `tests/test_messages.py::test_others_message_lists_them_by_volume_with_the_date` (ahora termina con la invitación de C1).
  - `tests/test_messages.py::test_others_message_never_passes_the_telegram_limit` (ahora termina con la invitación de C1).
