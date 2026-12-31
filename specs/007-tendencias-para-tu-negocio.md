# 007 · Tendencias para tu negocio

## Estado

Implementada. Ajuste del 28 de diciembre de 2026 (fechas que vienen): Implementada.
Ajuste del 31 de diciembre de 2026 (México): Implementado (2026-12-31). Aprobado por la responsable el 2026-12-31.
Ajuste del 31 de diciembre de 2026 (palabras de política, C2b): Implementado (2026-12-31). Aprobado por la responsable el 2026-12-31.

## Problema

Una persona con un emprendimiento ve todas las tendencias del día, pero no sabe cuáles le sirven para publicar.

## Objetivo

La persona escribe «ideas» y recibe hasta 3 fechas que vienen en su país y hasta 5 tendencias del día aptas para publicar, de temas distintos, junto con el negocio que escribió en `.env`.
Las fechas van primero, porque le sirven a cualquier negocio; las tendencias pueden encajar o no.
El texto para pegar en el chat de IA es la especificación 008.

## Fuera de alcance

- El texto para pegar en el chat de IA (especificación 008).
- Llamar a un modelo de IA desde el bot.
- Guardar el negocio de la persona fuera de `.env`.
- Detectar tragedias o crímenes con código.
- Cambiar el negocio desde Telegram: se cambia en `.env` y se vuelve a arrancar el bot.
- Mostrar titulares o enlaces «ver más» en las ideas.
- Fechas de pago (quincena y fin de mes): no hay fuente de que sean días de pago en estos países, y le quitan cupos a las fechas comerciales. Las únicas excepciones son las dos Quincenas de México (15 de enero y 15 de diciembre de 2027), que sí están en la lista.
- Fechas calculadas con reglas (por ejemplo «tercer domingo de octubre»): las fechas se escriben una por una.
- Notas por fecha: el nombre de la fecha basta.
- El calendario escolar B (agosto) y las fechas de 2028.

## Ejemplo de respuesta

Con `PAIS=CO`, `RUBRO=panadería de barrio en Yopal`, hoy 4 de enero de 2027 y las tendencias de la captura real del 2026-12-02 tomadas como datos del día (🔖 es el emoji de «Otros» en las ideas, C4):

```
📅 Tendencias de Colombia del 4 de enero de 2027
Negocio: panadería de barrio en Yopal

🗓️ Fechas que vienen
1. 6 ene · Día de Reyes (en 2 días)
2. 25 ene · Regreso a clases (en 21 días)

🔥 Tendencias de hoy
1. ⚽ barcelona - atlético madrid (200 mil+)
2. 🔖 2 de diciembre (20 mil+)
3. 🎬 locutor (10 mil+)
4. 🔖 declaración (10 mil+)
5. 🔖 puente (2 mil+)
```

## Lista de fechas

Las fechas van escritas una por una, en este orden, hasta el 31 de diciembre de 2027. «Países» vacío quiere decir los 6. «Aviso» es cuántos días antes empieza a salir la fecha: 42 (6 semanas) para las fechas grandes y 21 (3 semanas) para el resto.

| Fecha | Nombre | Países | Aviso |
|---|---|---|---|
| 2026-12-24 | Nochebuena | | 21 |
| 2026-12-25 | Navidad | | 42 |
| 2026-12-31 | Fin de año | | 21 |
| 2027-01-01 | Año Nuevo | | 21 |
| 2027-01-06 | Día de Reyes | | 21 |
| 2027-01-07 | Regreso a clases | MX | 42 |
| 2027-01-11 | Regreso a clases | VE | 42 |
| 2027-01-15 | Quincena | MX | 21 |
| 2027-01-25 | Regreso a clases | CO | 42 |
| 2027-02-02 | Día de la Candelaria | MX | 21 |
| 2027-02-14 | San Valentín | PE, CL, VE, AR, MX | 42 |
| 2027-03-01 | Regreso a clases | AR | 42 |
| 2027-03-03 | Regreso a clases | CL | 42 |
| 2027-03-08 | Día de la Mujer | | 21 |
| 2027-03-08 | Regreso a clases | PE | 42 |
| 2027-03-25 | Semana Santa | | 21 |
| 2027-04-30 | Día del Niño | MX | 42 |
| 2027-05-01 | Día del Trabajo | | 21 |
| 2027-05-09 | Día de la Madre | CO, PE, CL, VE | 42 |
| 2027-05-10 | Día de la Madre | MX | 42 |
| 2027-05-15 | Día del Maestro | MX | 21 |
| 2027-06-20 | Día del Padre | | 42 |
| 2027-08-28 | Día de los Abuelos | MX | 21 |
| 2027-09-15 | Noche Mexicana (Fiestas Patrias) | MX | 42 |
| 2027-09-18 | Amor y Amistad | CO | 42 |
| 2027-10-17 | Día de la Madre | AR | 42 |
| 2027-10-31 | Halloween | CO, PE, CL, VE | 21 |
| 2027-11-02 | Día de Muertos | MX | 21 |
| 2027-11-26 | Black Friday | | 42 |
| 2027-12-12 | Día de la Virgen de Guadalupe | MX | 42 |
| 2027-12-15 | Quincena | MX | 21 |
| 2027-12-16 | Inicio de las posadas | MX | 42 |
| 2027-12-24 | Nochebuena | | 21 |
| 2027-12-25 | Navidad | | 42 |
| 2027-12-31 | Fin de año | | 21 |

Fuentes, revisadas por la responsable el 28 de diciembre de 2026:
- Regreso a clases CO: calendario académico 2027 de los colegios públicos de Bogotá (Alcaldía de Bogotá).
- Regreso a clases AR: CABA, inicial y primaria.
- Regreso a clases VE: regreso oficial después de Navidad, cronograma escolar 2026-2027.
- Regreso a clases PE y CL: año escolar 2027 de cada país.
- Día del Padre CL: se celebra el domingo 20, aunque la fecha legal sea el 19.
- Fechas de México (MX): las dio la responsable el 31 de diciembre de 2026.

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
- **Y** ~~un texto que contiene «ideas» dentro de una frase («dame ideas») no es el comando: sigue las reglas de la spec 005.~~ Reemplazado por `007-mejora.md` C1: un mensaje con la palabra «ideas» o «idea» en cualquier parte es el comando.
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

### C2b: Palabras de política fuera

- **Dado** la lista de palabras de `src/tendencias_bot/palabras_fuera.py`, un archivo de datos junto a `textos.py` que cada persona puede editar, y que empieza con: decreto, hezbolá, presidente, presidenta, congreso, senado, elecciones, ministro, ministra, gobierno, guerra y reforma
- **Cuando** se eligen las ideas
- **Entonces** no aparece ninguna tendencia que contenga una de esas palabras como palabra completa, sin importar mayúsculas ni tildes: quedan fuera «Decreto», «decreto 1234», «HEZBOLA» y «presidente petro».
- **Y** «decretos» sí puede salir, porque no es la palabra completa «decreto».
- **Y** la tendencia excluida no ocupa su tema: si hay otra tendencia apta del mismo tema, sale esa (C3 se aplica sobre las que quedan).
- **Y** con la captura real `tests/fixtures/trends_internal_CO_2026-12-27_noche.html` (tomada a las 20:24, donde Google le dio a «decreto» el número 3 y a «hezbolá» el 11), salen, en este orden: «crystal palace - arsenal», «loteria de boyaca 26 de diciembre 2026», «servicio geológico colombiano», «aeropuerto internacional el dorado» e «iphone».
- **Y** con la captura de C3 las ideas no cambian.
- **Y** si la lista trae una palabra vacía o de solo espacios (por ejemplo `""` o `" "`), esa se ignora y las demás siguen funcionando: una línea mal escrita no deja «ideas» sin tendencias (decidido el 2026-12-31).
- **Y** el resumen, el detalle de una categoría y la búsqueda por nombre no usan esta lista.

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
- **Y** el mensaje no pasa de 4096 caracteres, aunque `RUBRO` sea largo: con un `RUBRO` de 200 caracteres (C1c), 3 fechas y 5 tendencias de 100 caracteres cada una, el mensaje cabe. Por eso esta especificación no recorta tendencias; el recorte con «…y N más» llega con la especificación 008 (C3).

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
- **Entonces** la sección de fechas sale completa (C11 a C16).
- **Y** en la sección «🔥 Tendencias de hoy» salen las que haya, numeradas desde 1.
- **Y** si no hay ninguna, esa sección trae el texto que dice que hoy no hay tendencias que sirvan para publicar.

### C7: Datos viejos o sin datos

- **Dado** los casos C9, C10 y C10b de la especificación 002
- **Cuando** la persona escribe «ideas»
- **Entonces** con datos viejos, el mensaje empieza con el mismo aviso ⚠️ con la fecha de los datos que el resumen; después salen la línea de fecha, «Negocio: …», las fechas y las tendencias.
- **Y** las fechas se eligen con el día de hoy, no con la fecha de los datos.
- **Y** sin datos, el mensaje trae «Negocio: …», la sección de fechas y la sección «🔥 Tendencias de hoy» con el mismo mensaje sin datos del resumen. No trae la línea de fecha 📅, porque no hay datos.
- **Y** esto cambia lo que hacía este criterio sin datos (solo el mensaje sin datos). Aprobar este ajuste cuenta como la aprobación para modificar las pruebas de la sección «Pruebas que cambian» (AGENTS.md §3), solo en el formato de las secciones y en el caso sin datos.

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

### C11: Fechas que vienen

- **Dado** `PAIS=CO` y hoy 4 de enero de 2027 (hora de Bogotá)
- **Cuando** la persona escribe «ideas»
- **Entonces** después de la línea «Negocio: …» y una línea en blanco sale «🗓️ Fechas que vienen» con, en este orden: Día de Reyes (6 ene) y Regreso a clases (25 ene).
- **Y** después de una línea en blanco sale «🔥 Tendencias de hoy» con las tendencias de C3.

### C12: Aviso de cada fecha y máximo 3

- **Dado** cualquier país y cualquier día
- **Cuando** se eligen las fechas
- **Entonces** sale cada fecha del país que cae entre hoy (incluido) y hoy más su aviso (incluido), ordenadas por fecha, máximo 3.
- **Y** si dos fechas caen el mismo día, va primero la que está antes en la lista.
- **Y** con `PAIS=VE` y hoy 4 de enero de 2027 salen Día de Reyes (6 ene), Regreso a clases (11 ene) y San Valentín (14 feb, a 41 días, dentro de su aviso de 42).

### C12b: Mínimo 2 fechas

- **Dado** que dentro de su aviso salen menos de 2 fechas
- **Cuando** se eligen las fechas
- **Entonces** se completan con las próximas fechas del país que no salieron, en orden de fecha, hasta tener 2.
- **Y** con `PAIS=CO` y hoy 16 de enero de 2027 salen Regreso a clases (25 ene) y Día de la Mujer (8 mar).
- **Y** con `PAIS=PE` y hoy 16 de enero de 2027 salen San Valentín (14 feb) y Día de la Mujer (8 mar), porque Día de la Mujer va antes que Regreso a clases en la lista.
- **Y** con `PAIS=CO` y hoy 1 de febrero de 2027 salen Día de la Mujer (8 mar) y Semana Santa (25 mar).

### C13: Por país

- **Dado** la lista de fechas
- **Cuando** se eligen las fechas
- **Entonces** salen solo las que no tienen países o las que traen el país de `PAIS`.
- **Y** con `PAIS=AR` y hoy 10 de octubre de 2027 salen Día de la Madre (17 oct) y Black Friday (26 nov); Halloween no sale.
- **Y** con `PAIS=CL` y hoy 1 de marzo de 2027 salen Regreso a clases (3 mar) y Día de la Mujer (8 mar).

### C13b: Fechas de México en enero

- **Dado** `PAIS=MX` y hoy 4 de enero de 2027
- **Cuando** se eligen las fechas
- **Entonces** salen Día de Reyes (6 ene), Regreso a clases (7 ene) y Quincena (15 ene).
- **Y** San Valentín (14 feb) no sale, aunque está dentro de su aviso, porque solo caben 3.

### C13c: Fechas de México en diciembre

- **Dado** `PAIS=MX` y hoy 1 de diciembre de 2027
- **Cuando** se eligen las fechas
- **Entonces** salen Día de la Virgen de Guadalupe (12 dic), Quincena (15 dic) e Inicio de las posadas (16 dic).
- **Y** Navidad (25 dic) no sale porque solo caben 3.
- **Y** Nochebuena (24 dic) no sale porque está a 23 días y su aviso es de 21.

### C14: Forma de cada línea

- **Dado** una fecha elegida
- **Cuando** se arma el mensaje
- **Entonces** sale numerada desde 1, como «1. 6 ene · Día de Reyes (en 2 días)», con el mes abreviado en minúsculas.
- **Y** si la fecha es hoy dice «(hoy)», y si es mañana, «(mañana)»: con `PAIS=CO` y hoy 6 de enero de 2027, la primera línea es «1. 6 ene · Día de Reyes (hoy)».

### C15: Un solo lugar para las fechas

- **Dado** la lista de fechas
- **Cuando** se revisa el código
- **Entonces** vive en un solo archivo, `src/tendencias_bot/fechas.py`, junto a `textos.py`, con la fecha, el nombre, los países (vacío = todos) y el aviso de cada una.
- **Y** los títulos de las secciones, los meses abreviados, «(hoy)», «(mañana)» y el texto sin fechas viven en `textos.py`.

### C16: Fin de la lista

- **Dado** que la lista termina el 31 de diciembre de 2027
- **Cuando** se eligen las fechas con `PAIS=CO` y hoy 28 de diciembre de 2027
- **Entonces** sale solo Fin de año (31 dic), porque no hay más fechas para completar.
- **Y** con hoy 1 de enero de 2028, la sección «🗓️ Fechas que vienen» trae el texto «No tengo fechas cargadas para las próximas semanas.».

## Decisiones de bajo cómputo y bajo costo

- Usa la misma captura del día que el resumen: 0 consultas extra a Google, 1 llamada a `sendMessage` por mensaje.
- Con `RUBRO` vacío no se consulta a Google: la respuesta no necesita tendencias.
- Sin dependencias nuevas. `RUBRO` se lee de `.env` al arrancar, con el código que ya lee el token (`config.py`).
- La elección de las ideas es código determinista del dominio (`domain/`), sin red, y reutiliza `classify` y `sort_by_volume`.
- Los textos viven en `textos.py`.
- El límite de 5 es fijo (decidido el 2026-12-22): mantiene corto el mensaje y estable la prueba de C3.
- Las palabras de C2b salen de un archivo local, sin dependencias nuevas ni IA: la comparación usa solo la biblioteca estándar (`unicodedata`, `casefold` y `re`).
- Las fechas salen de un archivo local: 0 consultas extra y sin dependencias nuevas. Salen aunque Google falle.
- Las fechas van escritas una por una hasta el 31 de diciembre de 2027, en lugar de reglas, para que el código y las pruebas sean mínimos.
- La función que elige las fechas recibe el día de hoy como parámetro, para que las pruebas no dependan del reloj.
- El límite de 200 caracteres de `RUBRO` (decidido el 2026-12-26) asegura que el mensaje de «ideas», con las fechas y el texto para pegar de la especificación 008, nunca pase el límite de Telegram, ni siquiera con una sola tendencia.

## Restricciones de implementación

- El negocio se lee de `.env` con `config.py` y llega al bot como un parámetro obligatorio, igual que el país de la especificación 006. Las pruebas también lo leen de un `.env` de prueba. Aprobar esta especificación cuenta como la aprobación para agregar ese parámetro en las llamadas de las pruebas existentes, sin cambiar sus aserciones (AGENTS.md §3).
- La clave queda en español (`RUBRO`), igual que `PAIS` en la especificación 006, porque la edita una persona no técnica.
- El valor de `RUBRO` nunca se registra en el log: es un dato de la persona.
- «Hoy» es el día en la hora de Bogotá para los 6 países, como en el resto del bot. En Chile y Argentina, entre la medianoche de allá y la de Bogotá, el día puede ir atrasado; se acepta (decidido el 2026-12-28). En México pasa al revés: el día de Bogotá va una hora adelantado, y entre las 11 p. m. y la medianoche de allá ya es el día siguiente; se acepta (decidido el 2026-12-31).
- La elección de las fechas es código del dominio (`domain/`), sin red: recibe la lista, el país y el día de hoy, y no importa nada de los adaptadores.
- La elección de las ideas recibe la lista de palabras de C2b como parámetro obligatorio (`pick_ideas(trends, blocked_words)`), igual que las fechas: el dominio no importa `palabras_fuera.py`.

## Pruebas que cambian

Con el ajuste del 28 de diciembre de 2026 cambian estas pruebas, solo en el formato de las secciones y en el caso sin datos (C7):

- `tests/test_messages_ideas.py::test_spec_example_with_the_real_fixture`
- `tests/test_messages_ideas.py::test_starts_with_the_date_line_then_the_business`
- `tests/test_messages_ideas.py::test_lines_are_numbered_with_emoji_and_volume`
- `tests/test_messages_ideas.py::test_no_ideas_says_there_is_nothing_to_publish`
- `tests/test_messages_ideas.py::test_old_data_keeps_the_stale_notice_first`
- `tests/test_messages_ideas.py::test_fits_telegram_with_the_longest_business_and_long_terms`
- `tests/test_bot_ideas.py::test_c7_without_data_the_ideas_say_there_are_no_trends`

Con el ajuste del 31 de diciembre de 2026 (México) cambia esta prueba:

- `tests/test_dates.py::test_c15_the_list_has_23_dates_up_to_the_end_of_2027` (pasa de 23 a 35 fechas).

Con el ajuste del 31 de diciembre de 2026 (palabras de política, C2b), las llamadas a `pick_ideas` de estas pruebas reciben la lista de palabras como argumento nuevo, sin cambiar sus aserciones (aprobado por la responsable el 2026-12-31):

- todas las de `tests/test_ideas.py`
- `tests/test_messages_ideas.py::test_spec_example_with_the_real_fixture`
- `tests/test_bot_ideas.py::test_c1_the_command_gets_the_date_line_and_the_business`
- `tests/test_bot_ideas.py::test_c1b_a_trend_named_ideas_does_not_win_over_the_command`

## Decisiones

- C2 no basta: Google cambia la categoría de un mismo término en el mismo día. El 27 de diciembre de 2026 «decreto» tenía el número 10 a las 18:50 y el 3 a las 20:24, y «hezbolá» tenía el 11. Por eso C2b filtra por palabras (decidido el 2026-12-31).
- «declaración» no entra en la lista de C2b: cambiaría C3 y el C1 de la especificación 008 (decidido el 2026-12-31).
- Con datos viejos, el título «🔥 Tendencias de hoy» se deja igual: el aviso ⚠️ de arriba ya aclara la fecha de los datos (decidido el 2026-12-27).
