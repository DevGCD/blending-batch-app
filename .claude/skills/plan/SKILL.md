---
name: plan
description: Elaborar o actualizar el plan técnico de una funcionalidad a partir de su especificación revisada.
disable-model-invocation: true
---

# Plan técnico de funcionalidad

Prepara `plan.md` junto a `spec.md` (`specs/<id-funcionalidad>/plan.md`).
Sigue `CLAUDE.md` y `docs/Proceso_Desarrollo.md`. Este skill no genera código,
migraciones ejecutables ni `tasks.md`.

## Pasos

1. **Entrada.** Recibe la ruta de la especificación. Léela completa, junto con
   los requisitos que cita en `docs/Master_Document.md` (generado: no se edita),
   las decisiones de arquitectura del maestro (§8) y el código existente.
2. **Precondición.** Comprueba que la especificación fue auditada y que el
   usuario autorizó planificar. No deduzcas la aprobación porque el archivo
   exista ni por su campo Estado: si no hay confirmación explícita del usuario,
   pídela antes de redactar y anótala en el plan.
3. **Dudas de diseño.** Identifica las que afecten al diseño, consúltalas al
   usuario y avanza solo en lo que no dependa de ellas.
4. **Redacción.** Crea o actualiza `plan.md` en español, con estas secciones:
   - Estado y referencia a la especificación.
   - Resumen de la solución.
   - Módulos y archivos que se crearán o modificarán.
   - Flujo de datos y responsabilidades.
   - Cambios de persistencia y migraciones (descritos, no ejecutables).
   - Interfaces o contratos necesarios.
   - Permisos y tratamiento de errores.
   - Pruebas o revisiones vinculadas a cada criterio de aceptación.
   - Orden de implementación y dependencias.
   - Riesgos concretos y decisiones pendientes.

## Criterios de diseño

- Marca como «No aplica» las secciones innecesarias; no inventes componentes
  para completarlas. Ajusta el detalle al alcance (código, documentación o
  configuración).
- Respeta el monolito modular con enfoque hexagonal y SOLID. Introduce
  abstracciones solo cuando tengan una utilidad clara.
- Reutiliza lo existente; no añadas dependencias sin justificarlas.
- Distingue **decisiones acordadas** (con su fuente) de **propuestas**.
- Si detectas un cambio de requisitos, plantéalo al usuario; no modifiques
  la especificación en silencio.

## Verificación antes de entregar

Comprueba que cada criterio de aceptación de la especificación tiene una
verificación concreta prevista: una prueba, si el criterio es de
comportamiento, o una revisión de contenido, si es documental. En entregas
exclusivamente documentales, las pruebas de ejecución se registran como
«no aplican» (sección 4 de `docs/Proceso_Desarrollo.md`). Comprueba también
que no se añadió alcance fuera de la especificación y que las rutas y módulos
citados son coherentes con el repositorio.

## Cierre

- Informa el archivo generado, la cobertura de criterios de aceptación y las
  decisiones pendientes.
- Deja el plan pendiente de auditoría de Codex y de aprobación del usuario;
  no lo marques como aprobado.
