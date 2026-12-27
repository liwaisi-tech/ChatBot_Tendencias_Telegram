# 008 · Texto para tu chat de IA

## Estado

Aprobada

## Problema

La persona ya ve las tendencias que le sirven, pero no sabe cómo conectarlas con su negocio.

## Objetivo

Cada tendencia del comando «ideas» llega con un texto listo para copiar y pegar en el chat de IA que la persona ya usa, que le pide ideas de publicación para su negocio.

## Fuera de alcance

- Cambiar qué tendencias se eligen (especificación 007).
- Llamar a un modelo de IA desde el bot.
- Copiar con un toque.

## Criterios de aceptación

### C1: Texto para pegar

- **Dado** `RUBRO=panadería de barrio en Yopal`, `PAIS=CO` y una tendencia elegida sin titulares
- **Cuando** se arma el mensaje de «ideas»
- **Entonces** debajo de la tendencia aparece «Copia y pega en tu chat de IA:» y el texto: «Tengo un negocio: panadería de barrio en Yopal. Hoy en Colombia es tendencia en Google «{término}». Dame 2 ideas de publicación para redes que conecten esta tendencia con mi negocio. Si la tendencia trata de una tragedia, de política o de un tema delicado, dime que no la use.»
- **Y** el país sale de `PAIS`, con el nombre visible de la especificación 006: con `PAIS=PE` dice «Hoy en Perú es tendencia en Google «{término}»…».

### C1b: Datos viejos

- **Dado** el caso de datos viejos de la especificación 007 (C7), con una captura del 2 de diciembre de 2026
- **Cuando** se arma el mensaje de «ideas»
- **Entonces** el mensaje conserva el aviso ⚠️ con la fecha de los datos.
- **Y** cada texto para pegar dice «El 2 de diciembre de 2026 en Colombia fue tendencia en Google «{término}»…» en lugar de «Hoy en Colombia es tendencia en Google «{término}»…».
- **Y** el resto del texto no cambia.

### C2: Titular cuando existe

- **Dado** una tendencia elegida que el RSS del día trae con titulares
- **Cuando** se arma su texto
- **Entonces** después del término dice «, por la noticia «{título del primer titular}»».

### C3: Límite de Telegram

- **Dado** un rubro y titulares largos
- **Cuando** se arma el mensaje
- **Entonces** nunca pasa de 4096 caracteres: se quitan las últimas tendencias y se agrega «…y N más».
- **Y** con un `RUBRO` de 200 caracteres, el límite de la especificación 007 (C1c), cabe al menos una tendencia con su texto.

### C4: Un solo lugar para el texto

- **Dado** el texto para pegar
- **Cuando** se revisa el código
- **Entonces** su plantilla vive en `textos.py`, para que cada persona pueda cambiar la redacción sin tocar otra cosa.

## Decisiones de bajo cómputo y bajo costo

- 0 consultas extra a Google y ninguna llamada a un modelo de IA.
- Sin dependencias nuevas.
- Las pruebas de C1 a C4 las escribe la responsable antes del taller y quedan fallando en la rama `taller/practica`. Ese día nadie las modifica: el agente solo escribe el código que las hace pasar.

## Restricciones de implementación

- Se implementa después de la especificación 007, el día del taller (2027-01-16), en la rama `taller/practica`.
- Las plantillas con «Hoy…» y con la fecha de los datos (C1b) viven las dos en `textos.py` (C4).
- La fecha de C1b es la fecha real de la captura, que puede ser anterior a ayer.

## Preguntas abiertas

Ninguna.
