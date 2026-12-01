# Especificaciones

Aquí se describe cada funcionalidad antes de escribir su código.
Una especificación dice qué debe pasar, no cómo programarlo.

## Cómo se trabaja

1. Copia `_plantilla.md` como `NNN-nombre.md`, con el siguiente número libre: `001-poc-fuente-de-datos.md`.
2. Llena todas las secciones. El agente puede redactarla contigo.
3. Deja el estado en **Borrador** mientras haya preguntas abiertas.
4. La responsable del repositorio la revisa y la marca como **Aprobada**.
5. Solo entonces se escribe código, en una rama propia para esa especificación.
6. Cada criterio de aceptación (Dado / Cuando / Entonces) se vuelve al menos una prueba.
7. Primero la prueba fallando, después el código que la hace pasar (TDD).
8. El pull request nombra su especificación, por ejemplo `specs/001-poc-fuente-de-datos.md`.
9. Al terminar, el estado cambia a **Implementada** en el mismo pull request.

## Reglas cortas

- Una especificación, una funcionalidad.
- Si cambia lo que se pidió, primero se actualiza la especificación y luego el código.
- Si un escenario no se puede comprobar con una prueba, la especificación no está lista.

Las reglas completas están en `AGENTS.md`.
