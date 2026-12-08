# 001 · PoC de la fuente de tendencias

## Estado

Implementada (2026-12-07). Aprobada el 2026-12-01; hipótesis H1–H8 y C1 corregidas con la evidencia del día 1 y aprobadas por la responsable (2026-12-02). Decisión tomada con 2 días medidos, por excepción aprobada por la responsable (2026-12-07).

## Problema

El bot necesita saber, sin costo, de qué categoría es cada tendencia de Colombia.
Hoy no sabemos si alguna fuente gratuita de Google entrega esa categoría de forma estable.

## Objetivo

Decidir, a más tardar el viernes 4 de diciembre de 2026, cómo obtiene el bot la categoría de cada tendencia sin costo.
Para eso se prueba el servicio interno de Google Trends (opción B) y se compara con el RSS de Google Trends.
Si la opción B se descarta, se prueba la opción A: los términos del RSS de Google Trends buscados en los titulares de las secciones de Google Noticias Colombia.
La PoC solo captura, interpreta, mide y decide.

## Fuera de alcance

- El bot de Telegram, el resumen y el detalle para las personas.
- La caché de 24 horas para usuarios.
- Cualquier despliegue.
- Capturas automáticas: todo se ejecuta a mano, cuando la responsable lo pide en la sesión.

## Hipótesis por comprobar

Vienen de una investigación hecha con una IA y nadie las ha probado. Al probarlas se marcan **Confirmada** o **Descartada**, con fecha y evidencia.

| # | Hipótesis | Estado |
|---|---|---|
| H1 | El servicio es el que usa https://trends.google.com/trending?geo=CO&hl=es-419, llamado batchexecute, con el RPC `i0OFE`. | **Descartada** (2026-12-02): la página no llama a `i0OFE`; una petición directa responde sin datos y con estado `[7]` (permiso negado), igual que en [trendspy #21](https://github.com/sdil87/trendspy/issues/21) desde noviembre de 2026. |
| H2 | La dirección real no es `https://google.com` (error del script de la investigación); se confirma en las peticiones de red de la página, abierta a mano en el navegador. | **Confirmada con cambio** (2026-12-02): la dirección real es la página misma, `GET https://trends.google.com/trending?geo=CO&hl=es-419&hours=24`. Evidencia: archivo HAR del navegador y una petición sin cookies que respondió 200. |
| H3 | La consulta es `[None, None, "CO", 0, None, 24, 1]`: `0` = todas las categorías, `24` = horas. | **Descartada** (2026-12-02): no hay consulta aparte; país y horas van en la dirección (`geo=CO`, `hours=24`; `hours` acepta 4, 24, 48 o 168). |
| H4 | La respuesta empieza con `)]}'` y trae listas por posición, sin nombres de campo. | **Descartada en parte** (2026-12-02): la respuesta es HTML; las tendencias vienen en el bloque `AF_initDataCallback({key: 'ds:0', ... data:[null, [filas]]})`, filas de 13 posiciones sin nombres de campo. |
| H5 | El término está en `item[0]`. | **Confirmada** (2026-12-02), en las 126 filas. |
| H6 | La lista de IDs de categoría está en `item[10]`. | **Confirmada** (2026-12-02): ninguna fila vino sin categorías. |
| H7 | Tabla de IDs: 1 Automóviles y vehículos, 2 Belleza y moda, 3 Negocios y finanzas, 4 Entretenimiento, 5 Comidas y bebidas, 6 Juegos, 7 Salud, 8 Pasatiempos y ocio, 9 Trabajos y educación, 10 Ley y Gobierno, 11 Otro, 13 Mascotas y animales, 14 Política, 15 Ciencia, 16 Compras, 17 Deportes, 18 Tecnología, 19 Viajes y transporte, 20 Clima. Solo 4, 17 y 18 coinciden en tres fuentes. El 12 no aparece. | **Confirmada en parte** (2026-12-07): entre los días 1 y 2 aparecieron las IDs 1, 3–11, 14–20; las 4, 17 y 18 traen tendencias que el mapa clasifica. No apareció la 2, la 12 ni la 13. |
| H8 | La respuesta trae volumen de búsquedas y titulares (deseable, no obligatorio). | **Confirmada en parte** (2026-12-02): volumen en `item[6]`; los titulares vienen solo como IDs (`item[11]`), sin texto. |
| H9 | Cada sección de Google Noticias Colombia tiene su propio RSS. | **No aplica** (2026-12-07): la opción B no se descartó, así que la opción A no se probó. |

## Mapa de categorías

| Categoría del bot | IDs de Google |
|---|---|
| Noticias y política | 14, 10 |
| Deportes | 17 |
| Entretenimiento | 4 |
| Ciencia y tecnología | 15, 18 |
| Otros | cualquier otra ID, incluida la 11 |

Varias categorías: la tendencia va a una sola categoría del bot, con esta prioridad: Noticias y política > Deportes > Entretenimiento > Ciencia y tecnología.
Las IDs que van a "Otros" se ignoran si alguna otra ID de la tendencia cae en una de las 4.

"Google dijo Otro" (ID 11, u otra ID fuera del mapa) y "no encontré la categoría" (falta el campo o viene vacío) son casos distintos.
El segundo nunca se convierte en "Otros": se cuenta aparte en el log.

## Criterios de aceptación

### C1: Dirección y consulta confirmadas

- **Dado** la página de Tendencias actuales abierta a mano en Colombia
- **Cuando** se revisan sus peticiones de red
- **Entonces** la spec registra la dirección real (H1, H2, H3), y una captura hecha con esa dirección responde 200 sin clave, sesión ni cookies y trae el bloque `ds:0`.

### C2: Posición del término y de las categorías

- **Dado** una respuesta real guardada en `tests/fixtures/`
- **Cuando** el adaptador la interpreta
- **Entonces** devuelve una lista de tendencias, cada una con su término y sus categorías, y la prueba compara al menos 3 términos con los visibles en la página ese día.

### C3: Una consulta por fuente y por día

- **Dado** que hoy ya hay una captura de una fuente en SQLite
- **Cuando** se ejecuta de nuevo la captura ese día
- **Entonces** no se hace ninguna petición a esa fuente y se usa lo guardado; el log muestra cuántas consultas externas se hicieron ese día (máximo 2 con la opción B y 5 con la A).

### C4: Respuestas crudas guardadas

- **Dado** una captura exitosa
- **Cuando** termina
- **Entonces** la respuesta cruda queda en SQLite, en la tabla de su fuente (una tabla para el servicio interno y otra para el RSS), con fecha y hora de captura; la base vive en `data/` y Git la ignora.

### C5: Porcentaje de cobertura

- **Dado** una captura con tendencias de categoría conocida, de "Otro" y sin categoría
- **Cuando** se calcula la cobertura
- **Entonces** el porcentaje es: tendencias con alguna categoría distinta de 11 / tendencias totales; las tendencias sin categoría cuentan en el total y se reportan aparte. Se mide sobre las IDs de Google, no sobre las 4 categorías del bot: una tendencia solo con la ID 5 cuenta como cubierta.

### C6: Mapa a las 4 categorías del bot

- **Dado** una tendencia con una sola ID de la tabla de mapa
- **Cuando** se clasifica
- **Entonces** queda en la categoría del bot que dice la tabla, y una ID fuera del mapa queda en "Otros".

### C7: Varias categorías

- **Dado** una tendencia con IDs `[17, 14]`, otra con `[5, 4]` y otra con `[5, 3]`
- **Cuando** se clasifican
- **Entonces** quedan en Noticias y política, Entretenimiento y Otros, respectivamente.

### C8: "Otro" no es lo mismo que "no encontré la categoría"

- **Dado** una tendencia con ID 11 y otra sin el campo de categorías
- **Cuando** se clasifican
- **Entonces** la primera queda en "Otros" y la segunda queda marcada como "sin categoría", y el log registra el número de tendencias sin categoría.

### C9: Prueba de contrato

- **Dado** una respuesta guardada a la que se le quitó o movió la posición del término o de las categorías
- **Cuando** el adaptador la interpreta
- **Entonces** falla con un error claro que dice qué posición no encontró, y nunca devuelve tendencias en "Otros".

### C10: Respuesta de respaldo (plan B)

- **Dado** una captura real de cada fuente exportada a `tests/fixtures/` con su fecha en el nombre
- **Cuando** la consulta a Google falla (error de red, tiempo agotado o 429)
- **Entonces** se usa la última respuesta guardada y se informa su fecha de captura.

### C11: Corte inmediato de la opción B

- **Dado** cualquiera de estas situaciones: no hay forma de traer categorías que el código pueda clasificar (por ID o por nombre), la consulta exige clave, sesión o cookies, Google responde 429 o captcha, o el día 1 no aparece ningún campo de categoría
- **Cuando** ocurre
- **Entonces** la opción B se descarta ese mismo día, se deja de consultar el servicio interno y la decisión queda en Resultados con su evidencia. Una cobertura baja no es motivo de corte: se completan los 3 días.

### C12: Opción A (solo si B se descarta)

- **Dado** el RSS de Google Trends y las 4 secciones de Google Noticias capturados el mismo día, una tras otra
- **Cuando** se busca cada término en los titulares de cada sección
- **Entonces** se reporta el porcentaje de tendencias que quedan en alguna de las 4 categorías; no hay umbral de aprobación y la responsable decide con ese dato.

### C13: Comparación RSS vs servicio interno y decisión

- **Dado** las capturas de las dos fuentes de los mismos días
- **Cuando** se comparan
- **Entonces** Resultados muestra, por día: términos en común, términos solo en una fuente, y si cada fuente trae volumen, titulares y categoría; y la sección Decisión dice qué fuente usa el bot y por qué.

### C14: Términos de uso

- **Dado** las fuentes probadas
- **Cuando** se toma la decisión
- **Entonces** Resultados enlaza los términos de uso de cada una y anota cualquier restricción encontrada.

## Protocolo de la prueba

Día 1 (a más tardar el miércoles 2 de diciembre):
1. Abrir la página de tendencias en el navegador y confirmar H1, H2 y H3 en sus peticiones de red.
2. Capturar el servicio interno y luego el RSS de Google Trends; guardar ambas respuestas en SQLite.
3. Confirmar H4, H5 y H6; exportar una captura de cada fuente a `tests/fixtures/`; calcular la cobertura (C5) y revisar el corte (C11).

Días 2 y 3:
1. Repetir la captura de las dos fuentes (si B se descartó: RSS de Trends y las 4 secciones de Google Noticias).
2. Comparar la estructura con la del día 1 (mismas posiciones del término y las categorías) y calcular la cobertura.

Regla de decisión (viernes 4 de diciembre). Se adopta la opción B si cumple todo esto:
- se pueden traer categorías que el código puede clasificar, por ID o por nombre;
- es gratis, no pide ninguna clave y hace una sola consulta por fuente y por día;
- la cobertura (C5) es de al menos dos tercios cada uno de los 3 días;
- la estructura es la misma los 3 días.

Si no cumple, se recomienda la opción A con el porcentaje medido en C12.
Si B se descarta el día 2 o 3, se decide igual el viernes con los días medidos de A, y la limitación se anota en Decisión.

Excepción aprobada por la responsable (2026-12-07): los días 3 y 4 de diciembre no se capturaron y no se pueden recuperar, porque la página solo trae las últimas 24 horas.
Se decide con 2 días medidos (2 y 7 de diciembre), y la limitación queda anotada en Decisión.

## Decisiones de bajo cómputo y bajo costo

- Opción B: 2 consultas a Google por día (página de tendencias + RSS de Trends). Opción A: 5 (RSS de Trends + 4 secciones).
- La página de tendencias pesa cerca de 1,5 MB por consulta; se guarda completa en SQLite como respuesta cruda.
- Opción A: las 4 secciones se piden con 4 llamadas explícitas, una tras otra, sin bucle.
- Las consultas van una tras otra, con tiempo de espera máximo y sin reintentos si hay 429.
- Sin dependencias nuevas: `urllib`, `json`, `sqlite3` y `xml.etree` de la biblioteca estándar.

## Resultados

| Día | Fecha | Fuente | Tendencias | % distinta de "Otro" | Sin categoría | Estructura igual al día 1 |
|---|---|---|---|---|---|---|
| 1 | 2026-12-02 | Página de tendencias (`ds:0`) | 126 | 96,0 % (121) | 0 | — |
| 1 | 2026-12-02 | RSS de Trends | 10 | no trae categoría | — | — |
| 2 | 2026-12-07 | Página de tendencias (`ds:0`) | 111 | 94,6 % (105) | 0 | Sí |
| 2 | 2026-12-07 | RSS de Trends | 10 | no trae categoría | — | Sí |
| 3 | — | No se capturó | — | — | — | — |

- Día 1: se hicieron 3 consultas a Google, no 2: la página, el RSS y una prueba a `i0OFE` para descartar H1. La página se pidió una vez, a mano, y quedó guardada como captura del servicio interno.
- Día 2: 2 consultas a Google (la página y el RSS), un pedido cada una, sin 429 ni captcha. El adaptador leyó la página sin error de estructura: el término y las categorías siguen en las mismas posiciones.
- Día 3: no se capturó (ver la excepción en Regla de decisión).
- Comparación RSS vs servicio interno:
  - Día 1: 8 de los 10 términos del RSS están en la página; solo en el RSS: "medellín hoy" y "brasileirão serie a".
  - Día 2: los 10 términos del RSS están en la página; ninguno está solo en el RSS. La página trae 101 términos que el RSS no trae.
  - Los dos días: las dos fuentes traen volumen; solo la página trae categoría; solo el RSS trae el texto de los titulares (30 por día, 3 por tendencia).
- Reparto en las categorías del bot (página): día 1, Deportes 68, Otros 26, Noticias y política 19, Entretenimiento 12, Ciencia y tecnología 1; día 2, Deportes 46, Otros 27, Noticias y política 25, Entretenimiento 11, Ciencia y tecnología 2.
- Términos de uso:
  - Las dos fuentes están cubiertas por los [Términos del Servicio de Google](https://policies.google.com/terms?hl=es-419) (vigentes desde el 30 de julio de 2026). Prohíben "usar métodos automatizados para acceder a contenido de cualquiera de nuestros servicios, en incumplimiento con las instrucciones que pueden procesar las computadoras en nuestras páginas web (por ejemplo, archivos robots.txt…)", y abusar de los servicios o interferir con ellos.
  - [robots.txt de Trends](https://trends.google.com/robots.txt) (revisado el 2026-12-07) solo bloquea `/explore?` y `/trends/explore?`; no bloquea `/trending` ni `/trending/rss`.
  - Restricción para el bot: una consulta por fuente y por día, sin evadir límites (sección 4 de `AGENTS.md`), y revisar de nuevo `robots.txt` y los términos antes de publicar el bot.
- Decisión (2026-12-07): **se adopta la opción B**. El bot toma las tendencias y su categoría de la página de tendencias (bloque `ds:0`) y los titulares del RSS de Trends: 2 consultas a Google por día.
  - Por qué: cumple todo lo de la regla de decisión en los días medidos: trae IDs de categoría que el código clasifica, es gratis, sin clave ni sesión, con una consulta por fuente y por día; la cobertura fue de 96,0 % y 94,6 % (mínimo: 66,7 %), y la estructura fue la misma.
  - El RSS no sirve solo: no trae categoría y trae 10 tendencias contra 111–126 de la página. Se queda para los titulares.
  - La opción A no se probó (C12 y H9 no aplican).
  - Limitación: solo 2 días medidos, no seguidos (2 y 7 de diciembre), en vez de 3; la decisión se tomó después del plazo del 4 de diciembre. La fuente no está documentada y puede cambiar: el bot debe usar la respuesta guardada (C10) y avisar si la estructura cambia (C9).

## Relación con el plan

| Criterio | Tarea del plan de trabajo |
|---|---|
| C1, C2, C11 | Probar el servicio interno desde Colombia: dirección, consulta y posiciones |
| C3, C4, C5 | Medir la cobertura de categorías durante 3 días |
| C6, C7 | Definir el mapa de las categorías de Google a las 4 del bot |
| C8, C9 | Prueba que falla si cambia la estructura; "Otro" ≠ "sin categoría" |
| C10 | Preparar el plan B con una respuesta real guardada |
| C12, C13, C14 | Comparar el RSS con el servicio interno y decidir la fuente |

## Preguntas abiertas

- ¿Las tendencias de "Otros" se muestran, se esconden o solo se cuentan en el resumen? Pasa a la spec del bot cuando haya más claridad para definirla.
- Texto exacto del aviso cuando el bot usa la respuesta guardada. Propuesta: "⚠️ Hoy no pude traer las tendencias. Te muestro las del {fecha}." Pasa a la spec del bot cuando haya más claridad para definirla.
- ¿Cuáles son las URLs de las 4 secciones de Google Noticias Colombia y corresponden a las 4 categorías del bot? (H9) No aplica (2026-12-07): se adoptó la opción B y la opción A no se probó.
