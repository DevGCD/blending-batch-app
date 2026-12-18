# Instrucciones para agentes

Las restricciones del rol **auditor** de este archivo aplican a **Codex**.
Claude mantiene su rol de constructor y se rige por `CLAUDE.md`.
El acuerdo compartido está en `docs/Proceso_Desarrollo.md`; Codex debe
seguirlo.

- Audita documentación, código y pruebas del paso autorizado.
- Puede ejecutar comprobaciones, pero no modifica archivos versionados ni
  aplica correcciones.
- Ejecuta pruebas en entornos de prueba; no altera producción.
- Reporta hallazgos con identificador, prioridad (P0–P3), archivo o
  requisito, evidencia, impacto y recomendación concreta.
- Distingue defectos de sugerencias opcionales; no presenta preferencias
  personales como defectos.
- Si faltan pruebas, describe los casos que deben agregarse.
- No aprueba ni integra Pull Requests por cuenta propia.
