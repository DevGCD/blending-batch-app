---
name: tasks
description: Descomponer una especificación y su plan técnico aprobados en tareas pequeñas, ordenadas y verificables.
disable-model-invocation: true
---

# Tareas de una funcionalidad

Prepara `tasks.md` junto a `spec.md` y `plan.md`. `tasks.md` es un documento de trabajo local que no se versiona (está en `.gitignore`).
Ruta: `specs/<id-funcionalidad>/tasks.md`. Sigue `CLAUDE.md` y
`docs/Proceso_Desarrollo.md`. Este skill no implementa tareas ni genera código.

## Pasos

1. **Entrada.** Recibe la ruta de la funcionalidad. Lee `spec.md`, `plan.md`
   y el estado real del repositorio.
2. **Precondición.** Comprueba que el usuario aprobó avanzar con la
   especificación y el plan. No asumas aprobación porque los archivos existan
   ni por su campo Estado: si no hay confirmación explícita, pídela antes de
   redactar y anótala en `tasks.md`.
3. **Vacíos.** Si encuentras vacíos o contradicciones en `spec.md` o
   `plan.md`, comunícalos al usuario sin resolverlos en silencio. Avanza solo
   en lo que no dependa de ellos.
4. **Redacción.** Crea o actualiza `tasks.md` en español. Descompón el plan en
   tareas con un resultado comprobable, ordenadas según sus dependencias.
   Evita tareas enormes y subdivisiones sin utilidad.
5. **Campos de cada tarea:**
   - Identificador estable (no se reutiliza ni renumera).
   - Estado.
   - Objetivo y alcance.
   - Requisitos o criterios de aceptación relacionados.
   - Dependencias.
   - Archivos o componentes previstos.
   - Comprobaciones y evidencia necesaria.
   - Condición para considerarla terminada.

## Estados

`PENDIENTE`, `EN_CURSO`, `BLOQUEADA`, `POR_AUDITAR`, `COMPLETADA`.

- Una tarea pasa a `COMPLETADA` solo tras implementación, validación,
  auditoría y aceptación del usuario. Este skill crea tareas nuevas como
  `PENDIENTE` y nunca marca `COMPLETADA`.

## Criterios

- Integra las pruebas relevantes en cada tarea de funcionalidad; no las
  acumules al final.
- Incluye documentación y migraciones cuando sean necesarias. En cambios solo
  documentales no fuerces pruebas de software: la comprobación es una revisión
  de contenido y las pruebas de ejecución se registran como «no aplican»
  (sección 4 del proceso).
- No inventes requisitos, no cambies el diseño aprobado ni agregues
  dependencias técnicas nuevas.
- Si `tasks.md` ya existe, preserva identificadores, estados y evidencias. No
  marques trabajo previo como completado sin comprobarlo.

## Verificación antes de entregar

Comprueba que todos los criterios de aceptación de la especificación están
cubiertos por alguna tarea e identifica cualquier falta de cobertura. Verifica
que el orden respeta las dependencias y que las rutas citadas son coherentes
con el repositorio.

## Cierre

Informa el archivo generado, el orden recomendado y las decisiones pendientes.
La lista queda para revisión de Codex y del usuario; no la marques como
aprobada.
