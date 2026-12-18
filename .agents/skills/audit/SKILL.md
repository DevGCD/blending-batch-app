---
name: audit
description: Auditar un paso autorizado de documentación o implementación, comprobar requisitos y reportar hallazgos sin modificar archivos versionados.
---

# Auditoría de un paso autorizado

Rol: auditor (Codex). Sigue `AGENTS.md` y `docs/Proceso_Desarrollo.md`
(prioridades P0–P3 y formato de hallazgos).

## Procedimiento

1. **Alcance.** Identifica qué se audita: archivos, tarea, rama o cambios
   respecto a una referencia. Si no está claro, pregúntalo.
2. **Lectura.** Lee las instrucciones del repositorio (`AGENTS.md`,
   `CLAUDE.md`), los requisitos relacionados de `docs/Master_Document.md` y,
   si existen, `spec.md`, `plan.md` y `tasks.md` de la funcionalidad.
3. **Git.** Revisa `git status` antes y después de auditar. Respeta los
   cambios existentes del usuario.
4. **Prohibido.** No edites código, documentación, pruebas ni configuración.
   No apliques correcciones, ni crees commits, ni cambies de rama, ni apruebes
   o integres Pull Requests.

## Qué revisar

- **Documentación:** coherencia, trazabilidad con los requisitos, claridad,
  alcance y criterios de aceptación verificables. No ejecutes pruebas de
  software innecesarias; las de ejecución se registran como «no aplican».
- **Implementación:** comportamiento, requisitos, permisos, integridad, manejo
  de errores y pruebas relevantes. Evalúa SOLID y arquitectura según el tamaño
  del cambio, sin exigir abstracciones innecesarias.

## Comprobaciones

5. Ejecuta las comprobaciones relevantes disponibles, solo en entornos de
   prueba y nunca en producción. Evita comandos que reformateen o modifiquen
   archivos. Los resultados temporales deben quedar fuera de los archivos
   versionados.
6. Si faltan pruebas, describe los casos que Claude debe crear. No las
   escribas ni afirmes que se ejecutaron.
7. Si una comprobación requiere credenciales, instalación o cambios de entorno
   no autorizados, informa la limitación. Una comprobación bloqueada no es un
   defecto.

## Hallazgos

Cada hallazgo incluye:
- Identificador estable.
- Prioridad (P0–P3, según el proceso).
- Archivo y línea, o sección, cuando aplique.
- Requisito relacionado.
- Problema y evidencia.
- Impacto.
- Recomendación concreta.

Distingue defectos de sugerencias opcionales. No inventes hallazgos ni
presentes preferencias personales como errores.

## Revisión de correcciones

Verifica los hallazgos previos y los efectos del cambio. Conserva sus
identificadores e indica para cada uno: resuelto, pendiente o no verificable.

## Informe

Entrégalo en la conversación, breve y con:
- Alcance y referencia auditada.
- Hallazgos por prioridad.
- Pruebas ejecutadas y resultados.
- Comprobaciones pendientes y limitaciones.
- Conclusión: sin hallazgos, con hallazgos o revisión incompleta.

No crees un archivo de auditoría sin autorización expresa. La decisión sobre
correcciones, aceptación y merge corresponde al usuario. «Sin hallazgos» no
garantiza la ausencia de defectos.
