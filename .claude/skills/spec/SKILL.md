---
name: spec
description: Elaborar o actualizar una especificación de funcionalidad antes de planificar su implementación.
disable-model-invocation: true
---

# Especificación de funcionalidad

Prepara `specs/<id-funcionalidad>/spec.md` para una funcionalidad o tarea
autorizada por el usuario. Sigue `CLAUDE.md` y `docs/Proceso_Desarrollo.md`.
Este skill no genera código, plan ni tareas de implementación.

## Pasos

1. **Entrada.** Confirma la funcionalidad autorizada. Si el alcance no está
   claro, pregunta antes de redactar.
2. **Consulta.** Lee `docs/Master_Document.md` (generado: no se edita) y el
   estado real del repositorio (`app/`, `docs/`, `specs/`). Si ya existe una
   especificación, actualízala en lugar de crear otra.
3. **Dudas y contradicciones.** Identifica dudas de negocio y contradicciones
   entre el maestro, el código y las especificaciones. No inventes respuestas:
   prepara lo que no dependa de ellas y deja el estado en borrador. Presenta
   cada contradicción al usuario antes de continuar con el trabajo afectado;
   el contenido que no depende de ella puede seguir avanzando.
4. **Identificador.** Usa el acordado; si no hay, propón uno corto en
   minúsculas y con guiones, y pide confirmación en el resumen final.
5. **Redacción.** Escribe en español, en el archivo
   `specs/<id-funcionalidad>/spec.md`, con estas secciones y ninguna más:
   - Estado: `borrador` o `pendiente de revisión`.
   - Objetivo.
   - Referencias a requisitos del maestro (por su identificador, p. ej. FR-*,
     NFR-*, reglas C-*, tal como figuran allí).
   - Alcance y exclusiones.
   - Actores y permisos.
   - Comportamiento esperado.
   - Reglas, validaciones y errores.
   - Criterios de aceptación: numerados y comprobables.
   - Ejemplos relevantes: normales, límites y errores.
   - Dudas y decisiones pendientes.

## Criterios de redacción

- Distingue **requisito existente** (con su identificador del maestro) de
  **propuesta nueva** (marcada como tal y sujeta a decisión del usuario).
- No repitas el maestro: referencia sus requisitos y no inventes ninguno.
- Respeta las restricciones técnicas ya acordadas; deja los detalles de
  implementación para el plan técnico.
- Cada criterio de aceptación debe poder verificarse con una prueba o una
  revisión concreta; evita términos vagos.
- Los ejemplos ilustran los criterios; no añaden requisitos.

## Verificación antes de entregar

Comprueba claridad, coherencia (sin contradicciones internas ni con el
maestro) y verificabilidad de cada criterio. Verifica que cada identificador
citado existe en el maestro.

## Cierre

- Informa el archivo generado, los requisitos cubiertos y las decisiones que
  necesitas del usuario.
- No marques la especificación como aprobada: debe pasar por auditoría de
  Codex y decisión del usuario.
