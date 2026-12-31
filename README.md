# ChatBot_Tendencias_Telegram
Repositorio del código para un chatbot de telegram que te resume las tendencias de búsqueda de un país, diseñado para gastar poco cómputo y poco dinero

El país se elige con la línea `PAIS` del archivo `.env`: CO (Colombia, el que se usa si no la escribes), PE, CL, VE, AR o MX.

Para recibir ideas de tendencias que te sirvan para tu negocio, escribe en el archivo `.env` una línea `RUBRO` con lo que vendes y dónde, por ejemplo: `RUBRO=panadería en Bogotá`.
Usa máximo 200 caracteres. Si la dejas vacía, el bot te explica cómo llenarla.
Después de cambiarla, vuelve a arrancar el bot.
En Telegram, escribe «ideas» o toca el botón «Ideas para mi negocio».
Recibes hasta 3 fechas que vienen en tu país (por ejemplo, Día de Reyes) y hasta 5 tendencias del día aptas para publicar.
