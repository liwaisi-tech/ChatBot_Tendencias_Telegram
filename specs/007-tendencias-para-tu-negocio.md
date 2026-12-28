# 007 · Tendencias para tu negocio

## Estado

Implementada

## Problema

Una persona con un emprendimiento ve todas las tendencias del día, pero no sabe cuáles le sirven para publicar.

## Objetivo

La persona escribe «ideas» y recibe hasta 5 tendencias del día aptas para publicar, de temas distintos, junto con el negocio que escribió en `.env`.
El texto para pegar en el chat de IA es la especificación 008.

## Fuera de alcance

- El texto para pegar en el chat de IA (especificación 008).
- Llamar a un modelo de IA desde el bot.
- Guardar el negocio de la persona fuera de `.env`.
- Detectar tragedias o crímenes con código.
- Cambiar el negocio desde Telegram: se cambia en `.env` y se vuelve a arrancar el bot.
- Mostrar titulares o enlaces «ver más» en las ideas, salvo el titular dentro del texto para pegar (especificación 008).

## Ejemplo de respuesta

Con `RUBRO=panadería en Bogotá` y la captura real del 2026-12-02 (🔖 es el emoji de «Otros» en las ideas, C4):

```
📅 Tendencias de Colombia del 2 de diciembre de 2026
Negocio: panadería en Bogotá

1. ⚽ barcelona - atlético madrid (200 mil+)
2. 🔖 2 de diciembre (20 mil+)
3. 🎬 locutor (10 mil+)
4. 🔖 declaración (10 mil+)
5. 🔖 puente (2 mil+)
```

## Criterios de aceptación

"Texto normalizado" es la misma regla de las especificaciones 004 y 005: minúsculas, sin tildes, sin espacios al inicio o al final y sin emojis ni símbolos al inicio.
"Tema" de una tendencia es el primer número de categoría que trae Google para ella. «Otro» (11) cuenta como un tema más.
"Tendencia apta" es una tendencia con categoría de Google que no trae el número 14 ni el 10, es decir, que el bot no clasifica como «Noticias y política».

### C1: Comando

- **Dado** el bot corriendo con `RUBRO=panadería en Bogotá` en `.env`
- **Cuando** la persona escribe «ideas», «Ideas», «IDEAS» o « ideas », o toca el botón «Ideas para mi negocio»
- **Entonces** recibe un solo mensaje que empieza con la línea de fecha del resumen y, en la línea siguiente, «Negocio: panadería en Bogotá».
- **Y** el valor de `RUBRO` se limpia como el token: sin espacios al inicio o al final y sin comillas que lo encierren.

### C1b: «ideas» gana sobre el nombre de una tendencia

- **Dado** tendencias del día que incluyen una llamada «ideas»
- **Cuando** la persona escribe «ideas»
- **Entonces** recibe las ideas para su negocio y no el detalle de esa tendencia (spec 005).
- **Y** un texto que contiene «ideas» dentro de una frase («dame ideas») no es el comando: sigue las reglas de la spec 005.
- **Y** los botones de categoría y «ver otras» se revisan antes que «ideas»; el nombre de una tendencia, después.

### C1c: `RUBRO` demasiado largo

- **Dado** un `RUBRO` de más de 200 caracteres, después de limpiarlo como en C1
- **Cuando** se arranca el bot
- **Entonces** el bot se detiene antes de llamar a Telegram y a Google.
- **Y** muestra en la consola un mensaje en español con el límite de 200 caracteres y un ejemplo: `RUBRO=panadería en Bogotá`.
- **Y** el mensaje no muestra el token ni el valor de `RUBRO`.
- **Y** con un `RUBRO` de exactamente 200 caracteres el bot arranca sin error.

### C2: Política fuera

- **Dado** tendencias con el número 14 o el 10 de Google, incluidas las que traen otro número además (por ejemplo `(10, 14)` o `(4, 10)`), y tendencias sin categoría
- **Cuando** se eligen las ideas
- **Entonces** ninguna de ellas aparece.

### C3: Una por tema

- **Dado** la captura real `tests/fixtures/trends_internal_2026-12-02.html`
- **Cuando** se eligen las ideas
- **Entonces** salen, en este orden: «barcelona - atlético madrid», «2 de diciembre», «locutor», «declaración» y «puente».
- **Y** la regla es: de cada tema se toma la tendencia apta de mayor volumen; luego esas se ordenan de mayor a menor volumen y se toman hasta 5. Las tendencias sin volumen van al final. Entre empatadas se conserva el orden de Google, igual que en el resumen.

### C3b: Tema y emoji de una tendencia con varias categorías

- **Dado** una tendencia apta con los números `(8, 17)` y otra con `(17,)`
- **Cuando** se eligen las ideas
- **Entonces** salen las dos: la primera es del tema 8 y la segunda del tema 17.
- **Y** las dos llevan el emoji ⚽, porque el emoji sale de la categoría del bot (la misma regla de prioridad del resumen), no del tema.

### C4: Forma de cada línea

- **Dado** una tendencia elegida
- **Cuando** se arma el mensaje
- **Entonces** sale numerada desde 1, con el emoji de su categoría del bot, su término y su volumen con el mismo formato del resumen (spec 002).
- **Y** las tendencias de «Otros» llevan el emoji 🔖, que se agrega solo para las ideas: el resumen y «ver otras» no cambian (decidido el 2026-12-26).
- **Y** el mensaje no pasa de 4096 caracteres, aunque `RUBRO` sea largo: con un `RUBRO` de 200 caracteres (C1c) y 5 tendencias de 100 caracteres cada una, el mensaje cabe. Por eso esta especificación no recorta tendencias; el recorte con «…y N más» llega con la especificación 008 (C3).

### C5: Rubro vacío

- **Dado** `.env` sin la línea `RUBRO`, con `RUBRO=` vacío o solo con espacios
- **Cuando** la persona escribe «ideas»
- **Entonces** recibe un mensaje que explica cómo escribir su negocio en `.env`, con un ejemplo (`RUBRO=panadería en Bogotá`), y que hay que volver a arrancar el bot. No recibe ninguna tendencia.
- **Y** el teclado se quita, igual que después de las ideas (C10).
- **Y** el bot no consulta a Google para responder ese mensaje.
- **Y** el resumen, las categorías y «ver otras» siguen funcionando.

### C6: Pocas o ninguna

- **Dado** menos de 5 tendencias aptas, o ninguna
- **Cuando** la persona escribe «ideas»
- **Entonces** recibe las que haya, numeradas desde 1.
- **Y** si no hay ninguna, recibe la fecha, la línea «Negocio: …» y un texto que dice que hoy no hay tendencias que sirvan para publicar.

### C7: Datos viejos o sin datos

- **Dado** los casos C9, C10 y C10b de la especificación 002
- **Cuando** la persona escribe «ideas»
- **Entonces** recibe el mismo aviso ⚠️ con la fecha de los datos, o el mismo mensaje sin datos, que en el resumen.

### C8: Sin consultas extra

- **Dado** que hoy ya se consultó Google
- **Cuando** la persona escribe «ideas»
- **Entonces** el bot no hace ninguna petición a Google y hace 1 llamada a `sendMessage`.

### C9: Ejemplo en `.env.example`

- **Dado** el archivo `.env.example`
- **Cuando** una persona lo copia como `.env`
- **Entonces** trae la línea `RUBRO=` vacía.
- **Y** la línea anterior es un comentario con un ejemplo, por ejemplo `# Tu negocio, por ejemplo: RUBRO=panadería en Bogotá`.

### C10: Botón en el teclado de categorías

- **Dado** el resumen con el teclado de categorías de la especificación 004
- **Cuando** llega el teclado
- **Entonces** trae 7 botones, en este orden: las 4 categorías, «Ideas para mi negocio», «Ver otras» y «Cancelar».
- **Y** van en filas de 2, como hoy: «📰 Noticias y política» y «⚽ Deportes»; «🎬 Entretenimiento» y «🔬 Ciencia y tecnología»; «Ideas para mi negocio» y «Ver otras»; «Cancelar» solo en la última fila.
- **Y** esto cambia el criterio C1 de la especificación 004, que decía 6. Aprobar esta especificación cuenta como la aprobación para modificar las pruebas de ese criterio (AGENTS.md §3), solo en el número y el orden de los botones.
- **Y** después de responder las ideas, el teclado se quita, igual que en el detalle de una categoría.

## Decisiones de bajo cómputo y bajo costo

- Usa la misma captura del día que el resumen: 0 consultas extra a Google, 1 llamada a `sendMessage` por mensaje.
- Con `RUBRO` vacío no se consulta a Google: la respuesta no necesita tendencias.
- Sin dependencias nuevas. `RUBRO` se lee de `.env` al arrancar, con el código que ya lee el token (`config.py`).
- La elección de las ideas es código determinista del dominio (`domain/`), sin red, y reutiliza `classify` y `sort_by_volume`.
- Los textos viven en `textos.py`.
- El límite de 5 es fijo (decidido el 2026-12-22): mantiene corto el mensaje y estable la prueba de C3.
- El límite de 200 caracteres de `RUBRO` (decidido el 2026-12-26) asegura que el mensaje de «ideas» con el texto para pegar de la especificación 008 nunca pase el límite de Telegram, ni siquiera con una sola tendencia.

## Restricciones de implementación

- El negocio se lee de `.env` con `config.py` y llega al bot como un parámetro obligatorio, igual que el país de la especificación 006. Las pruebas también lo leen de un `.env` de prueba. Aprobar esta especificación cuenta como la aprobación para agregar ese parámetro en las llamadas de las pruebas existentes, sin cambiar sus aserciones (AGENTS.md §3).
- La clave queda en español (`RUBRO`), igual que `PAIS` en la especificación 006, porque la edita una persona no técnica.
- El valor de `RUBRO` nunca se registra en el log: es un dato de la persona.

## Preguntas abiertas

Ninguna.
