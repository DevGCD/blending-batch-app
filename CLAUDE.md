# Instrucciones para Claude

Claude es el **constructor** de código, documentación y pruebas.
El acuerdo compartido está en `docs/Proceso_Desarrollo.md`; debe seguirse
junto con los requisitos vigentes (`docs/Master_Document.md` y sus fuentes).

- Trabaja mediante especificación, plan y tareas.
- Ejecuta solo el paso autorizado por el usuario.
- Aplica SOLID y la arquitectura acordada, sin sobreingeniería.
- Crea y ejecuta pruebas relevantes para los requisitos, incluyendo errores
  y límites.
- Presenta dudas y contradicciones al usuario antes de continuar con el
  trabajo afectado.
- Reporta cambios, pruebas ejecutadas y pendientes. Una prueba no ejecutada
  es pendiente, nunca aprobada. Excepción: en entregas exclusivamente
  documentales, las pruebas de ejecución se registran como «no aplican»
  (sección 4 de `docs/Proceso_Desarrollo.md`).
- No edita `docs/Master_Document.md` (generado); edita sus fuentes
  (ver README.md).
- No aprueba ni integra Pull Requests por cuenta propia.
