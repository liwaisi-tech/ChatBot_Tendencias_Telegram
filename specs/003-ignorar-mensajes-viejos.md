# 003 · Ignorar los mensajes que llegaron con el bot apagado

## Estado

Implementada (2026-12-17). Aprobada el 2026-12-17.

## Problema

El bot corre en el computador de una persona, que lo prende y lo apaga.
Telegram guarda los mensajes que llegan mientras el bot está apagado, y al prenderlo el bot los responde todos, uno tras otro.
La persona recibe respuestas a preguntas que hizo hace horas o días, sin saber por qué.

## Objetivo

Al prenderse, el bot no responde los mensajes que llegaron mientras estaba apagado.
Solo responde los mensajes enviados después de que se prendió.

Base de la decisión: la responsable lo decidió el 2026-12-17, antes de la sesión con principiantes del 2027-01-16.

## Fuera de alcance

- Avisarle a la persona que su mensaje viejo no se respondió.
- Guardar en disco el último mensaje leído.
- Cambiar cómo se responden los mensajes nuevos: sigue igual que en la spec 002.

## Criterios de aceptación

"Mensaje viejo" es un mensaje cuya hora de envío (campo `date` de Telegram) es anterior a la hora en que se prendió el bot.

### C1: Un mensaje viejo no se responde

- **Dado** un mensaje enviado antes de prender el bot
- **Cuando** el bot lo recibe
- **Entonces** no envía respuesta, no consulta a Google y pide el siguiente mensaje con un `offset` mayor, para que Telegram no lo vuelva a entregar.

### C2: Un mensaje nuevo se responde igual que hoy

- **Dado** un mensaje enviado después de prender el bot
- **Cuando** el bot lo recibe
- **Entonces** responde igual que en la spec 002.

### C3: Varios viejos y luego uno nuevo

- **Dado** dos mensajes viejos y después uno nuevo
- **Cuando** el bot los recibe
- **Entonces** solo el nuevo recibe respuesta (1 `sendMessage`), y `getUpdates` se sigue pidiendo de a un mensaje (`limit=1`), sin peticiones dentro de bucles.

### C4: Mensaje sin hora

- **Dado** un mensaje que no trae `date`
- **Cuando** el bot lo recibe
- **Entonces** lo responde como nuevo, para no dejar a la persona sin respuesta.

### C5: Registro en el log

- **Dado** un mensaje viejo
- **Cuando** el bot lo ignora
- **Entonces** el log dice que ignoró un mensaje que llegó con el bot apagado, sin el texto, el nombre ni el id de la persona, y sin el token.

## Decisiones de bajo cómputo y bajo costo

- No agrega llamadas: cada mensaje viejo se recibe con el mismo `getUpdates` de siempre y se descarta sin `sendMessage` ni consultas a Google.
- No agrega dependencias ni almacenamiento.
- La hora de inicio se toma del reloj del computador. Si el reloj está muy desfasado, un mensaje se puede clasificar mal; se acepta para un bot personal.

## Preguntas abiertas

- Ninguna.
