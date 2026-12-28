# 008 · Texto para tu chat de IA

## Estado

Aprobada (ajuste del 28 de diciembre de 2026: un solo texto con fechas y tendencias, aprobado por la responsable el 2026-12-27)

## Problema

La persona ya ve las fechas que vienen y las tendencias que le sirven, pero no sabe cómo conectarlas con su negocio.

## Objetivo

El mensaje de «ideas» termina con un solo texto listo para copiar y pegar en el chat de IA que la persona ya usa, con su negocio, su país, las fechas que vienen y las tendencias de hoy.
Con un solo texto, la IA cruza fechas, tendencias y negocio, y descarta las tendencias que no encajan con el negocio (decidido el 2026-12-28).

## Fuera de alcance

- Cambiar qué fechas o qué tendencias se eligen (especificación 007).
- Los titulares del RSS en el texto (antes C2).
- Llamar a un modelo de IA desde el bot.
- Copiar con un toque.

## Criterios de aceptación

### C1: Texto para pegar

- **Dado** `RUBRO=panadería de barrio en Yopal`, `PAIS=CO`, hoy 4 de enero de 2027 y las 5 tendencias elegidas de la captura que usa C3 de la especificación 007, tomadas como datos del día
- **Cuando** se arma el mensaje de «ideas»
- **Entonces** al final, después de las fechas y las tendencias, aparece «Copia y pega en tu chat de IA:» y el texto: «Tengo un negocio: panadería de barrio en Yopal, en Colombia. Estas fechas vienen pronto: Día de Reyes (6 ene), Regreso a clases (25 ene). Y estas son tendencias de hoy en Google: «barcelona - atlético madrid», «2 de diciembre», «locutor», «declaración», «puente». Dame 3 ideas de publicación para redes. Usa una tendencia solo si de verdad tiene que ver con mi negocio; si ninguna encaja, dímelo y apóyate en las fechas. No uses tendencias sobre tragedias, política o temas delicados.»
- **Y** las fechas son las mismas que salen en la sección «🗓️ Fechas que vienen» de la especificación 007, con el formato «{nombre} ({día} {mes abreviado})».
- **Y** el país sale de `PAIS`, con el nombre visible de la especificación 006: con `PAIS=PE` dice «Tengo un negocio: …, en Perú.».

### C1b: Datos viejos

- **Dado** el caso de datos viejos de la especificación 007 (C7), con una captura del 2 de diciembre de 2026
- **Cuando** se arma el mensaje de «ideas»
- **Entonces** el mensaje conserva el aviso ⚠️ con la fecha de los datos.
- **Y** el texto para pegar dice «Y estas fueron tendencias en Google el 2 de diciembre de 2026: …» en lugar de «Y estas son tendencias de hoy en Google: …».
- **Y** el resto del texto no cambia.

### C2: Sin tendencias aptas

- **Dado** que hoy no hay ninguna tendencia apta, o Google no trajo datos
- **Cuando** se arma el texto
- **Entonces** trae el negocio, el país y las fechas, sin la frase de las tendencias, y termina en «Dame 3 ideas de publicación para redes que aprovechen estas fechas.»

### C3: Límite de Telegram

- **Dado** un rubro largo
- **Cuando** se arma el mensaje
- **Entonces** nunca pasa de 4096 caracteres: se quitan las últimas tendencias, de la lista y del texto, y se agrega «…y N más» en la lista.
- **Y** con un `RUBRO` de 200 caracteres, el límite de la especificación 007 (C1c), cabe al menos una tendencia en la lista y en el texto.

### C4: Un solo lugar para el texto

- **Dado** el texto para pegar
- **Cuando** se revisa el código
- **Entonces** su plantilla vive en `textos.py`, para que cada persona pueda cambiar la redacción sin tocar otra cosa.

## Decisiones de bajo cómputo y bajo costo

- 0 consultas extra a Google y ninguna llamada a un modelo de IA.
- Sin dependencias nuevas.
- Sin titulares del RSS: el texto queda más corto y la IA ya entiende el término.
- Las pruebas de C1 a C4 las escribe la responsable antes del taller, con el texto de este ajuste, y quedan fallando en la rama `taller/practica`. Ese día nadie las modifica: el agente solo escribe el código que las hace pasar.

## Restricciones de implementación

- Requisito previo: la especificación 007 con las fechas que vienen (ajuste del 28 de diciembre de 2026) está en `main` antes del taller, porque este texto lee esas fechas.
- Se implementa el día del taller (2027-01-16), en la rama `taller/practica`.
- Las plantillas con «Y estas son tendencias de hoy…», con la fecha de los datos (C1b) y sin tendencias (C2) viven en `textos.py` (C4).
- La fecha de C1b es la fecha real de la captura, que puede ser anterior a ayer.

## Preguntas abiertas

Ninguna.
