# Proceso de desarrollo

## 1. Responsabilidades

### Claude — Constructor
- Crea y modifica código, documentación, pruebas y funciones.
- Trabaja únicamente en el paso autorizado.
- Implementa soluciones simples, aplicando SOLID y evitando sobreingeniería.
- Crea y ejecuta las pruebas necesarias para comprobar los requisitos
  (en entregas exclusivamente documentales, ver sección 4).
- Entrega un resumen de cambios, pruebas ejecutadas y dudas pendientes.

### Codex — Auditor
- Revisa cada entrega de Claude.
- Ejecuta pruebas y comprueba su calidad y cobertura de requisitos
  (en entregas exclusivamente documentales, revisa el contenido; ver sección 4).
- No modifica código, documentación, pruebas ni configuración.
- Si faltan pruebas, describe los casos que Claude debe agregar.
- Entrega hallazgos y recomendaciones claras, concretas y priorizadas.
- Distingue defectos de sugerencias opcionales.

### Responsable del proyecto — Usuario
- Resuelve contradicciones y dudas.
- Decide qué correcciones se realizan y en qué orden.
- Aprueba los Pull Requests y su integración a main.

## 2. Documentación compartida

Ambos asistentes consultan la documentación vigente del repositorio:
- Documento maestro y sus fuentes.
- Diseño funcional y técnico.
- Especificaciones, planes y tareas del paso actual.
- Plan de pruebas y decisiones registradas.

Se utilizan identificadores de requisitos para mantener trazabilidad.
Si hay contradicciones, se presentan al usuario antes de continuar
con el trabajo afectado.

## 3. Ciclo de trabajo

1. El usuario autoriza un paso.
2. Claude prepara o actualiza su especificación, plan y tareas.
3. Codex audita esos documentos.
4. El usuario resuelve dudas y selecciona correcciones.
5. Claude incorpora las correcciones autorizadas a la especificación, el plan
   y las tareas, y Codex verifica las que condicionan el inicio de la
   implementación.
6. Claude implementa y ejecuta pruebas.
7. Codex revisa la entrega y ejecuta comprobaciones independientes.
8. El usuario decide las correcciones.
9. Claude corrige y Codex verifica.
10. El usuario aprueba el Pull Request.

Claude y Codex trabajan de forma secuencial.

## 4. Pruebas y finalización

Las pruebas deben comprobar comportamientos y requisitos, incluyendo
errores y límites relevantes. No basta con que el código ejecute sin fallar.

Una entrega está lista para aprobación cuando:
- Cumple los requisitos del paso.
- Las pruebas necesarias pasan.
- Existe evidencia de los resultados.
- La documentación aplicable está actualizada.
- Los hallazgos que impiden cumplir los requisitos están resueltos.
- Los demás hallazgos pendientes están identificados, y el usuario registra
  por escrito su aceptación o aplazamiento.

Una prueba no ejecutada se informa como pendiente, nunca como aprobada.

Las entregas exclusivamente documentales se validan mediante revisión de
contenido. En ellas, las pruebas de ejecución se registran como
«no aplican», no como pendientes ni aprobadas.

## 5. Hallazgos de auditoría

Prioridades:
- P0 — Crítica: compromete seguridad, integridad o funcionamiento esencial.
- P1 — Alta: incumple un requisito o afecta un recorrido importante.
- P2 — Media: defecto de impacto limitado.
- P3 — Baja: mejora opcional o de claridad.

Cada hallazgo incluye:
- Identificador y prioridad.
- Archivo o requisito afectado.
- Problema y evidencia.
- Impacto.
- Recomendación concreta.

El usuario decide su tratamiento. Los asistentes no amplían el alcance
ni aplican correcciones sin que estén autorizadas.
