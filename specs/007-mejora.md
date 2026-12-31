# 007-mejora · Ideas por temas

## Estado

Implementada (2026-12-31)

Es una mejora de la especificación 007 (`007-tendencias-para-tu-negocio.md`). Reemplaza la línea de su C1b que dice que «dame ideas» no es el comando. Todo lo demás de la 007 sigue igual.

## Problema

Con «ideas», el bot entrega la tendencia más buscada de cada tema, y muchas no tienen que ver con el negocio.
La persona sabe qué temas le sirven, pero no puede pedirlos ni sabe cuáles existen.

## Objetivo

- La persona escribe un mensaje con la palabra «ideas» y uno o más temas, por ejemplo «ideas comida, entretenimiento» o «dame ideas para mi negocio usando el tema comidas». Recibe hasta 5 tendencias del día, solo de esos temas.
- La persona escribe «temas» y recibe la lista de temas que puede pedir.
- «ideas» solo sigue igual que hoy.

## Fuera de alcance

- Guardar los temas de la persona, en `.env` o en otro lugar.
- Botones nuevos para elegir temas.
- Adivinar los temas a partir de `RUBRO`.
- Entender palabras mal escritas, como «tecnolgia».
- Cambiar las fechas, el resumen o la especificación 008.

## Definiciones

- **Texto normalizado**: la misma regla de las especificaciones 004, 005 y 007. Minúsculas, sin tildes, sin espacios al inicio o al final y sin emojis ni símbolos al inicio.
- **Palabra**: cada pedazo del texto normalizado al separarlo por espacios y comas, sin los signos, comillas, paréntesis, guiones y emojis del inicio y del final: todo lo que no sea letra ni número. Así, «¿ideas?» es la palabra «ideas», «comida.» y «(comida)» son la palabra «comida», y «ideas «comida»» da la palabra «comida». Un pedazo que solo tiene signos o emojis, como «-» o «🍕», no es una palabra y no sale en «No reconocí» (decidido el 2026-12-31).
- **Tendencia apta**: la definición de la 007. Tiene categoría de Google, no trae el 14 ni el 10, y no contiene una palabra de `palabras_fuera.py` (007 C2 y C2b).
- **Tema pedido**: una fila de la tabla de temas que la persona nombró con alguna de sus palabras aceptadas.

## Criterios de aceptación

### C1: Comando con temas

- **Dado** el bot corriendo con `RUBRO` en `.env`
- **Cuando** el mensaje contiene la palabra «ideas» o «idea» en cualquier parte, en mayúsculas o minúsculas, por ejemplo «dame ideas para mi negocio usando el tema comidas»
- **Entonces** el bot responde con ideas, no con el resumen ni con el detalle de una tendencia, y lee los temas de todo el mensaje, antes y después de «ideas».
- **Y** «ideas» o «idea» debe ser una palabra completa: «ideal», «ideasx» o «idealista» no activan el comando.
- **Y** el orden en que se revisa un mensaje es este:
  1. Botones de categoría.
  2. «Ver otras».
  3. «temas» (C13).
  4. Ideas (este criterio).
  5. Detalle de una tendencia por su nombre (spec 005).
  6. Resumen o «No encontré» (spec 004).
- **Y** con tendencias del día que incluyen una llamada «ideas de regalos», el mensaje «ideas de regalos» da ideas y no el detalle de esa tendencia.
- **Y** «deportes» (botón de categoría) sigue dando el detalle de Deportes.

### C2: Lectura de los temas

- **Dado** el mensaje completo
- **Cuando** se lee
- **Entonces** se normaliza, se separa en palabras, se descartan las palabras de relleno y se busca cada palabra en la tabla de temas. Luego se quitan los temas repetidos, conservando el orden en que la persona los escribió.
- **Ejemplo:** «ideas para mi negocio incluye las tendencias de Tecnología, entretenimiento» da Ciencia y tecnología y Entretenimiento, en ese orden.
- **Ejemplo:** «dame ideas para mi negocio usando el tema comidas» da Comida y bebida, sin nota de «No reconocí».
- **Ejemplo:** «ideas ciencia y tecnología» da solo Ciencia y tecnología, una vez.
- **Y** cada nombre visible de la tabla, escrito tal cual, da su tema. Por ejemplo, «ideas Empleo y educación» da Empleo y educación, sin nota de «No reconocí».
- **Y** «negocio» es de relleno, pero «negocios» es el tema Negocios y finanzas.
- **Palabras de relleno:** ideas, idea, y, e, o, de, del, la, las, el, los, en, con, para, mi, mis, negocio, sobre, incluye, incluir, tendencia, tendencias, tema, temas, seccion, secciones, solo, quiero, dame, usando, usar, usa, me, por, favor, hoy.

### C3: Sin temas, igual que hoy

- **Dado** «ideas», «Ideas para mi negocio» (el botón) o un mensaje con «ideas» y solo palabras de relleno, como «dame ideas»
- **Cuando** el bot responde
- **Entonces** el mensaje es idéntico al de la especificación 007.
- **Y** «dame ideas» da exactamente el mismo mensaje que «ideas».
- **Y** las pruebas que hoy comparan el mensaje completo de «ideas» pasan sin cambios. Son `test_c1_the_command_gets_the_date_line_and_the_business` y `test_c1b_a_trend_named_ideas_does_not_win_over_the_command` en `tests/test_bot_ideas.py`, y `test_spec_example_with_the_real_fixture` en `tests/test_messages_ideas.py`.

### C4: Solo los temas pedidos

- **Dado** temas reconocidos
- **Cuando** se eligen las tendencias
- **Entonces** salen solo las tendencias aptas que tienen en su lista de categorías de Google, en cualquier posición, alguna categoría de esos temas.
- **Y** con temas, esta regla reemplaza «una por tema» de la 007 C3. Sin temas, la 007 C3 sigue igual.
- **Y** con la tendencia «ofertas soriana» `(5, 3, 16)` de `tests/fixtures/trends_internal_MX_2026-12-31.html`, «ideas comida» la incluye, aunque su primer número sea el 5 y no otro. «ideas compras» también la incluye.
- **Y** el emoji de cada línea sigue la 007 C3b y C4: sale de la sección del bot, no del tema pedido.

### C5: Reparto del límite de 5

- **Dado** uno o más temas reconocidos
- **Cuando** se eligen las tendencias
- **Entonces** se eligen por turnos, en el orden en que la persona escribió los temas. Sale la más buscada del primer tema, luego la más buscada del segundo, luego la segunda del primero, y así hasta 5.
- **Y** en su turno, cada tema toma su tendencia apta de mayor volumen que todavía no haya salido. Una tendencia que cae en dos temas sale una sola vez.
- **Y** un tema que se queda sin tendencias pierde su turno y siguen los demás.
- **Y** con un solo tema, salen las 5 más buscadas de ese tema.
- **Y** las elegidas se muestran de mayor a menor volumen, como en la 007. Entre empatadas se conserva el orden de Google, y las que no tienen volumen van al final.
- **Ejemplos** con la captura real `tests/fixtures/trends_internal_CO_2026-12-27.html`:
  - «ideas deportes, entretenimiento» da, en este orden: «crystal palace - arsenal», «al-nassr - al wasl», «manchester united - nottingham forest», «super concierto feria de cali 2026» y «lindsay lohan».
  - «ideas entretenimiento» da, en este orden: «super concierto feria de cali 2026», «lindsay lohan», «serginho», «johnny galecki» y «bobby cruz».
  - «ideas tecnologia, juegos» da, en este orden: «lotería de medellín 26 de diciembre del 2026», «loteria de boyaca 26 de diciembre 2026», «iphone», «el tiempo» y «playstation». «playstation» trae `(6, 18)`, cae en los dos temas y sale una sola vez.

### C6: Menos de 5, o ninguna

- **Dado** que los temas pedidos suman menos de 5 tendencias, o ninguna
- **Cuando** se arma el mensaje
- **Entonces** salen las que haya, sin completar con otros temas.
- **Y** si no hay ninguna, la sección de tendencias dice «Hoy no hay tendencias de {temas}. Escribe «ideas» para ver las de todos los temas.». Los temas van con sus nombres visibles, separados por coma.
- **Y** las fechas salen completas en los dos casos.
- **Ejemplo:** con la captura de C5, «ideas comida» da «Hoy no hay tendencias de Comida y bebida. Escribe «ideas» para ver las de todos los temas.».
- **Ejemplo:** con la captura de C5, «ideas salud, autos» da 2 tendencias, «juan fernando quintero» y «mers cov», y no se completa con otros temas.

### C7: Línea de temas

- **Dado** temas reconocidos
- **Cuando** se arma el mensaje
- **Entonces** justo después de «Negocio: …» va «Temas: {nombres visibles separados por coma}», en el orden en que la persona los escribió.
- **Y** sin temas, esa línea no sale.

### C8: Palabra no reconocida

Una palabra no reconocida es una que no es de relleno, no está en la tabla de temas y no es de política (C9).

- **Dado** una palabra no reconocida
- **Cuando** al menos otra palabra sí es un tema
- **Entonces** el bot sigue con los temas reconocidos y, al final del mensaje, agrega «No reconocí: {palabras}. Temas que puedes usar: {lista}.».
- **Ejemplo:** «ideas comida, tecnolgia» responde con el tema Comida y bebida y termina con «No reconocí: tecnolgia. Temas que puedes usar: …».
- **Cuando** ninguna palabra del mensaje es un tema
- **Entonces** primero va la nota «No reconocí: {palabras}. Temas que puedes usar: {lista}.», y después el mensaje de ideas de la 007, completo y sin cambios, con sus fechas y sus tendencias (decidido el 2026-12-31).
- **Ejemplo:** «dame ideas buenas para vender» empieza con «No reconocí: buenas, vender. Temas que puedes usar: …» y sigue con el mismo mensaje que «ideas».
- **Y** en los dos casos, las palabras van en el orden en que la persona las escribió, sin repetidos y como quedaron después de normalizarlas.
- **Y** `{lista}` son los nombres visibles de la tabla, en el orden de la tabla y separados por coma.

### C9: Política

- **Dado** «politica», «gobierno» o «noticias» en el mensaje
- **Cuando** se lee
- **Entonces** no cuentan como tema, y la nota dice «La política no entra en las ideas para publicar.» en lugar de «No reconocí».
- **Y** si en el mensaje hay palabras de política y palabras no reconocidas, primero va la frase de política y después la de «No reconocí». «Temas que puedes usar: {lista}.» sale una sola vez, al final de la nota.
- **Y** la nota va en el mismo lugar que en C8: al final si hay algún tema, al inicio si no hay ninguno.
- **Ejemplo:** «ideas politica» empieza con «La política no entra en las ideas para publicar. Temas que puedes usar: …» y sigue con el mismo mensaje que «ideas».

### C10: Fechas, rubro vacío y datos viejos

- **Dado** temas reconocidos
- **Cuando** la persona escribe un mensaje de ideas con temas
- **Entonces** las fechas salen igual que en la 007 (C11 a C16).
- **Y** con `RUBRO` vacío responde como la 007 C5, antes de leer los temas y sin consultar a Google.
- **Y** con datos viejos o sin datos, aplica la 007 C7. Sin datos, después de «Negocio: …» va igual la línea «Temas: …» de C7.
- **Y** con datos viejos o sin datos, las notas de C8 y C9 salen igual y en el mismo lugar: al final si hay algún tema, al inicio si no hay ninguno (decidido el 2026-12-31).

### C11: Sin consultas extra

- **Dado** que hoy ya se consultó Google para el país de `PAIS`
- **Cuando** la persona escribe un mensaje de ideas con temas
- **Entonces** el bot no hace ninguna petición a Google y hace 1 llamada a `sendMessage`.
- **Y** la caché por país de la 006 no cambia.

### C12: Un solo lugar

- **Dado** la tabla de temas y las palabras de relleno
- **Cuando** se revisa el código
- **Entonces** viven en un solo archivo de datos junto a `textos.py`, que es `src/tendencias_bot/temas.py`, como `palabras_fuera.py`. Los textos nuevos viven en `textos.py`.
- **Y** la función que elige las tendencias recibe los temas como parámetro opcional. Sin temas devuelve exactamente lo de hoy, para que la 008 y sus pruebas de la práctica no cambien.
- **Y** el dominio no importa `temas.py`: la tabla le llega como parámetro, igual que las palabras de `palabras_fuera.py` en la 007.

### C13: Preguntar qué temas hay

- **Dado** el bot corriendo, con o sin `RUBRO` en `.env`
- **Cuando** la persona escribe «temas», en mayúsculas o minúsculas, con o sin espacios alrededor, y con o sin los signos que se quitan de una palabra, por ejemplo «temas?» o «¿temas?» (decidido el 2026-12-31)
- **Entonces** recibe un solo mensaje con este contenido:
  1. La línea «🧩 Temas que puedes pedir en «ideas»:».
  2. Los 15 nombres visibles de la tabla, uno por línea, en el orden de la tabla.
  3. Una línea en blanco.
  4. «Ejemplo: ideas comida, entretenimiento».
- **Y** la lista se arma con la tabla de temas: si se agrega una fila a la tabla, aparece en el mensaje sin tocar otro texto.
- **Y** con `RUBRO` vacío también responde con la lista (decidido el 2026-12-31).
- **Y** no hace ninguna petición a Google, no dispara la descarga del día aunque nadie haya consultado hoy, y hace 1 llamada a `sendMessage`.
- **Y** con tendencias del día que incluyen una llamada «temas», el mensaje «temas» da la lista y no el detalle de esa tendencia.
- **Y** solo «temas» activa este mensaje. «ideas temas» da las ideas de siempre (C3), porque «temas» ahí es de relleno.

### C14: El saludo nombra «ideas» y «temas»

- **Dado** el bot corriendo
- **Cuando** la persona escribe `/start`
- **Entonces** el saludo, además de lo que dice hoy, incluye esta línea: «Escribe «ideas» para ver tendencias útiles para tu negocio, o «temas» para ver los temas que puedes pedir.»

## Tabla de temas

| Tema visible | Palabras aceptadas (sin tilde) | Categorías de Google | Nombre en la spec 001 |
|---|---|---|---|
| Ciencia y tecnología | tecnologia, tech, tecno, ciencia | 15, 18 | Ciencia, Tecnología |
| Entretenimiento | entretenimiento, entretencion, farandula, espectaculos | 4 | Entretenimiento |
| Deportes | deportes, deporte, futbol | 17 | Deportes |
| Comida y bebida | comida, comidas, bebida, bebidas, gastronomia | 5 | Comidas y bebidas |
| Belleza y moda | belleza, moda | 2 | Belleza y moda |
| Compras | compras, ofertas | 16 | Compras |
| Salud | salud | 7 | Salud |
| Viajes y transporte | viajes, turismo, transporte | 19 | Viajes y transporte |
| Mascotas y animales | mascotas, animales | 13 | Mascotas y animales |
| Negocios y finanzas | negocios, finanzas, economia | 3 | Negocios y finanzas |
| Juegos | juegos, videojuegos | 6 | Juegos |
| Autos y vehículos | autos, carros, motos, vehiculos | 1 | Automóviles y vehículos |
| Empleo y educación | empleo, trabajo, educacion | 9 | Trabajos y educación |
| Clima | clima | 20 | Clima |
| Pasatiempos | pasatiempos, hobbies | 8 | Pasatiempos y ocio |

- La categoría 11 (Otro) no tiene tema.
- La 14 (Política) y la 10 (Ley y Gobierno) quedan fuera por C9.
- La 12 no existe en el mapa de la spec 001.

**Verificado en el código y en las capturas (2026-12-31):**
- Cada tendencia guarda la lista completa de categorías de Google, no solo las 4 secciones del bot. Por ejemplo, «ofertas soriana» guarda `(5, 3, 16)`.
- La caché guarda la página cruda y la vuelve a leer con el mismo adaptador en los 6 países (CO, PE, CL, VE, AR, MX).
- En las capturas de `tests/fixtures/` aparecen los números del 1 al 11 y del 13 al 20.
- La 2 (Belleza y moda) solo aparece en México y la 13 (Mascotas y animales) solo en Perú. En los otros países esos temas pueden dar C6 («Hoy no hay tendencias de …»).

## Decisiones de bajo cómputo y bajo costo

- Filtra sobre la captura del día en caché: 0 consultas extra a Google.
- «temas» no lee la captura ni consulta a Google: 0 consultas.
- Sin dependencias nuevas. Las tildes se quitan con la normalización que ya existe en `domain/ideas.py`; no se agrega otra copia.
- Lista cerrada de palabras, sin corrector: lo que no está en la tabla cae en C8.
- Temas = categorías de Google, no las 4 secciones del bot (decidido el 2026-12-31).
- Sin relleno con otros temas: si los temas pedidos suman menos de 5, no se completa con otros (decidido y confirmado el 2026-12-31).

## Restricciones de implementación

- La tabla de temas y las palabras de relleno viven en `src/tendencias_bot/temas.py`, un archivo solo de datos, y los textos nuevos en `textos.py` (C12).
- La elección recibe los temas como parámetro opcional, por ejemplo `pick_ideas(trends, blocked_words, topics=None)`. Las llamadas de hoy no cambian.
- `messages.py` tiene 266 líneas. Si los mensajes nuevos lo pasan de 300, van a un módulo nuevo.
- Ningún archivo pasa de 300 líneas.

## Pruebas que cambian

La responsable aprobó este cambio el 2026-12-31.

- `tests/test_bot_ideas.py::test_c1b_a_phrase_with_ideas_is_not_the_command` comprueba que «dame ideas» no es el comando. Se reemplaza por la prueba de C3 («dame ideas» da el mismo mensaje que «ideas»).
- `messages.is_ideas` se borra, porque la detección de la palabra «ideas» la reemplaza (AGENTS.md §9). Sus comprobaciones en `tests/test_messages_ideas.py` y `tests/test_telegram.py` pasan a la función nueva. La responsable lo aprobó el 2026-12-31.
- Ninguna otra prueba existente cambia.

## Preguntas abiertas

- Ninguna. «Sin relleno con otros temas» se confirmó el 2026-12-31 (C6).
- La puntuación de las palabras (Definiciones) y las notas con datos viejos o sin datos (C10) se decidieron el 2026-12-31, antes de implementar.
