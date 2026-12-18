# Especificación «Integración continua» (trabajo F0-02)

## Estado

**Aprobada e implementada.** Se omite el historial de aprobaciones de esta edición pública.

- Nombre de la especificación: **Integración continua**.
- Trabajo del backlog: **F0-02** (`docs/Roadmap.md`), estado en el backlog: `PENDIENTE`.
- Fecha: 2026-12-01.

## Objetivo

Que las pruebas del repositorio se ejecuten de forma automática en GitHub cuando se propone o se integra un cambio en `main`, y que el resultado (correcto o fallido) sea visible, trazable al commit probado y no dependa de secretos de producción ni de archivos locales.

## Referencias a requisitos del maestro

| Identificador | Cómo se relaciona con este trabajo |
|---|---|
| NFR-11 | «CI runs the tests on each commit». Este trabajo cubre la parte de CI; el 90 % de cobertura del motor de cálculo es de la Fase 1 (ver D-3 sobre «cada commit») |
| NFR-04 | «No secrets in the repository»: el flujo de CI no usa secretos de producción ni los incorpora al repositorio |

Decisiones y diseño aplicables (no son requisitos del maestro): DP-17 (GitHub Actions, **resuelta** el 2026-12-01), DP-01 (Python 3.14, resuelta), DP-05 (dependencias, resuelta), diseño §11.1 (fila «CI») y plan de pruebas §1.2 (ambiente «Local / CI»: sin credenciales reales).

Casos del plan de pruebas (`docs/Plan_Pruebas.md`) que verifican este trabajo: P0-005, P0-006 y P0-007.

## Alcance y exclusiones

### Estado actual (comprobado en el repositorio)

| Elemento | Existe | Falta |
|---|---|---|
| Pruebas (`tests/`, 95 en F0-01) y `pytest.ini` (`testpaths = tests`) | Sí | — |
| Comando local documentado: `python -m pytest` (README) | Sí | Descripción del flujo remoto |
| `requirements.txt` con versiones fijas, incluidas pytest, pytest-cov y httpx | Sí | — |
| `.github/` y cualquier flujo de CI | No | El flujo (lo crea la implementación, no esta especificación) |
| DP-17 en diseño §11.1 y §12 y en backlog (F0-02 y §7) | Sí, **resuelta** | Actualizado el 2026-12-01 (D-4): P0-005 a P0-007 y la lista de «Decisiones que condicionan casos» del plan ya no citan DP-17 como pendiente |

### Incluido
1. Un flujo de GitHub Actions (DP-17) que se ejecuta en **Pull Requests hacia `main`** y en **pushes a `main`**.
2. En cada ejecución: usar Python 3.14, instalar `requirements.txt` y ejecutar las pruebas del repositorio sin credenciales reales.
3. Un resultado visible en GitHub (satisfactorio o fallido) asociado a la revisión probada.
4. Descripción del flujo en `README.md` (entregable del backlog), distinguiendo lo que se comprueba en remoto y lo que se comprueba en local.

### Excluido
Despliegue automático; conexiones reales a Graph o n8n; PostgreSQL (se incorporará cuando F0-03 lo requiera y **no se configura aquí**); protección de ramas obligatoria; matriz de sistemas operativos o de versiones de Python; umbral mínimo de cobertura; cualquier otra automatización (publicación de paquetes, notificaciones, análisis de seguridad, actualización automática de dependencias, etc.); cambios en las pruebas existentes salvo que la plataforma exija corregir un defecto real (se presentaría al usuario antes).

## Actores y permisos

- **Quien desarrolla** (Supervisor de Blending): abre Pull Requests y empuja a `main`; lee el resultado y los registros.
- **GitHub Actions**: ejecuta el flujo de forma automática. No requiere credenciales ni secretos del repositorio (criterio 7).
- **Usuario responsable**: decide la integración de los Pull Requests (`docs/Proceso_Desarrollo.md`). Este trabajo **no** impide integrar un Pull Request con la ejecución fallida: eso requeriría protección de ramas, excluida.

## Comportamiento esperado

Requisitos de comportamiento (qué debe ocurrir). Los detalles de implementación (forma de obtener Python 3.14, versiones de las acciones, caché, permisos) son decisiones de diseño del plan técnico y se listan en «Dudas y decisiones pendientes».

1. **Disparo.** Se abre un Pull Request hacia `main`, o se añaden commits a uno ya abierto, o se empuja un commit a `main`: el flujo se ejecuta sobre esa revisión. Un push a una rama que no es `main` y no tiene Pull Request hacia `main` **no** lo dispara.
2. **Ejecución.** El flujo parte de una copia limpia del repositorio en GitHub, usa un ejecutor Linux (D-1) y Python de la serie 3.14 (D-2), instala `requirements.txt` y ejecuta las pruebas del repositorio. Son las mismas pruebas que ejecuta el comando local del README.
3. **Resultado correcto.** Si la instalación termina bien y todas las pruebas pasan, la ejecución termina como satisfactoria.
4. **Resultado fallido.** Si una prueba falla, o la instalación de dependencias falla, o no se puede obtener Python 3.14, la ejecución termina como fallida y ese estado aparece en el Pull Request y en el commit.
5. **Diagnóstico.** El registro de la ejecución permite saber, sin repetirla en local, en qué etapa falló (instalación o pruebas) y, si fue una prueba, cuál y con qué mensaje.
6. **Trazabilidad.** Cada ejecución muestra el commit probado y la versión de Python usada.
7. **Independencia del entorno local.** El flujo no necesita secretos del repositorio, el `.env` local, un entorno virtual ni ningún archivo ignorado por Git.

## Reglas, validaciones y errores

| Situación | Resultado |
|---|---|
| Todas las pruebas pasan | Ejecución satisfactoria |
| Una o más pruebas fallan | Ejecución fallida; el registro nombra las pruebas que fallaron |
| `pip install -r requirements.txt` falla | Ejecución fallida, identificable como fallo de instalación (no como prueba rota) |
| No se dispone de Python 3.14 | Ejecución fallida; no se continúa con otra versión |
| Una prueba termina con advertencias (por ejemplo, la de Starlette y `httpx` ya conocida) | No hace fallar la ejecución; es el comportamiento local actual |
| El flujo necesitaría un secreto o archivo local para funcionar | Es un defecto del flujo: incumple los criterios 7 y 8 |
| Push a una rama que no es `main`, sin Pull Request | No se ejecuta (no hay evidencia remota para esa rama) |
| Pull Request con ejecución fallida | El estado fallido es visible; la decisión de integrarlo es del usuario |

## Criterios de aceptación

«Remota» = verificación sobre una ejecución real en GitHub Actions. «Local» = verificación sin ejecutar el flujo (lectura de archivos o del repositorio). Una comprobación local **no** sustituye a la remota (criterio 11).

| N.º | Criterio | Verificación | Caso del plan |
|---|---|---|---|
| 1 | Un Pull Request hacia `main` con un cambio correcto produce una ejecución del flujo que termina como satisfactoria y su estado aparece en el Pull Request | Remota: EV-M (enlace a la ejecución y estado en el Pull Request) | P0-006 |
| 2 | Un push a `main` produce una ejecución del flujo sobre el commit resultante | Remota: EV-M (enlace a la ejecución tras la integración autorizada por el usuario) | P0-006 |
| 3 | Un Pull Request hacia `main` con una prueba rota a propósito produce una ejecución que termina como fallida, y el estado fallido es visible en el Pull Request y en su commit. El Pull Request de prueba no se integra | Remota: EV-M | P0-005 |
| 4 | En la ejecución fallida del criterio 3, el registro permite identificar sin reproducirla en local la prueba que falló (su identificador) y el mensaje de la aserción | Remota: EV-M (extracto del registro) | P0-005 |
| 5 | Un fallo de instalación de dependencias se distingue en el registro de un fallo de prueba: las etapas «instalar dependencias» y «ejecutar pruebas» son separables en la ejecución y el fallo queda atribuido a una sola | Remota: EV-M con ejecución real (la ejecución del criterio 3 muestra la etapa de pruebas fallida; la separación de etapas se revisa en el registro) y revisión del flujo | P0-005 |
| 6 | Cada ejecución identifica el commit probado (su SHA) y la versión de Python 3.14 usada, visibles en la página de la ejecución o en su registro | Remota: EV-M (los datos se citan en la evidencia, como pide EV-A) | P0-005, P0-006 |
| 7 | El flujo no usa secretos del repositorio ni variables de producción: la revisión de su definición no encuentra referencias a secretos, ni a credenciales de producción, y una ejecución en un clon limpio (sin `.env`, sin `.venv`, sin otros archivos ignorados) termina satisfactoria | Local: revisión documental de la definición del flujo (EV-D). Remota: la ejecución del criterio 1 | P0-007, P0-006 |
| 8 | Ninguna prueba del repositorio necesita un archivo local, una variable de entorno de la aplicación ni una conexión externa para pasar en la ejecución remota | Remota: la ejecución del criterio 1 con el entorno del flujo sin variables de la aplicación; Local: revisión de la definición | P0-007 |
| 9 | El flujo se ejecuta con Python 3.14 y solo instala lo que declara `requirements.txt` (sin pasos de instalación adicionales de paquetes) | Local: revisión documental del flujo. Remota: versión de Python visible en el registro (criterio 6) | P0-006, P0-007 |
| 10 | El flujo no incluye despliegue, conexión a Graph o n8n, servicio de PostgreSQL, protección de ramas, matriz de sistemas o versiones, ni umbral de cobertura | Local: revisión documental de la definición del flujo | P0-007 |
| 11 | `README.md` describe el flujo (cuándo se ejecuta, qué ejecuta, dónde ver el resultado) y deja claro qué se comprueba en GitHub y qué en el equipo local (`python -m pytest`). La evidencia de F0-02 en `docs/Plan_Pruebas.md` marca cada ejecución como remota o local, y no se informa como aprobada una comprobación remota solo con una ejecución local | Local: revisión documental | P0-007 |
| 12 | El número de pruebas ejecutadas y aprobadas en la ejecución remota correcta coincide con el de la ejecución local de la misma revisión (o la diferencia se explica y el usuario la acepta) | Remota y local: EV-A/EV-M comparadas | P0-006 |

## Ejemplos relevantes

**Normal.** Se abre un Pull Request con un cambio sin efecto en el comportamiento. GitHub ejecuta el flujo, instala las dependencias, ejecuta las pruebas y marca el Pull Request como satisfactorio. La ejecución muestra el commit y Python 3.14 (criterios 1, 6, 12).

**Error: prueba rota.** En una rama de prueba se cambia a propósito una aserción para que falle y se abre un Pull Request hacia `main`, que no se integra. La ejecución termina como fallida, el Pull Request lo muestra, y el registro nombra la prueba y el mensaje (criterios 3 y 4).

**Error: instalación.** Si una versión fijada de `requirements.txt` no se puede instalar, la ejecución falla en la etapa de instalación, sin llegar a ejecutar pruebas (criterio 5). Es un ejemplo de lectura de registro, no se provoca a propósito en esta fase.

**Límite: sin Pull Request.** Se empuja una rama de trabajo sin abrir Pull Request hacia `main`: no hay ejecución del flujo. Para obtener la evidencia remota hay que abrir el Pull Request (D-3, resuelta).

**Límite: advertencia.** La advertencia conocida de Starlette sobre `httpx` aparece en el registro y la ejecución sigue siendo satisfactoria.

**Aislamiento.** En el equipo local existe un `.env` con un `SECRET_KEY`. Eso no afecta al flujo: GitHub parte de un clon limpio sin ese archivo (criterios 7 y 8).

## Dudas y decisiones pendientes

| ID | Tema | Estado y propuesta |
|---|---|---|
| D-1 | **Sistema operativo del ejecutor** | **Resuelta (2026-12-01): ejecutor Linux.** Consecuencia a tratar en el plan técnico, no en esta especificación: `tests/conftest.py` arma el entorno mínimo de los subprocesos con variables solo de Windows (`SYSTEMROOT`, `SYSTEMDRIVE`, `WINDIR`, `TEMP`, `TMP`); en Linux ese entorno tendría únicamente `PYTHONPATH`. No se sabe si las pruebas de arranque pasan sin cambios; si no pasan, el ajuste de las pruebas se presenta al usuario antes de hacerlo (criterio 12 detectaría una diferencia con la ejecución local) |
| D-2 | **Versión de Python** | **Resuelta (2026-12-01): serie 3.14** (último parche disponible), no 3.14.6 fijo. El registro muestra la versión exacta usada (criterio 6). La forma de obtener Python 3.14 queda para el plan técnico |
| D-3 | **«Cada commit» (NFR-11) frente al alcance aprobado** | **Resuelta (2026-12-01): confirmada.** Se aplica el alcance aprobado (PR hacia `main` y pushes a `main`) y no se cambia NFR-11. Los pasos de P0-005 y P0-006 se precisaron para exigir abrir un Pull Request hacia `main` |
| D-4 | **Plan de pruebas** | **Resuelta (2026-12-01): actualizar.** Hecho: P0-005 a P0-007 ya no citan DP-17 como pendiente y se retiró de la lista «Decisiones que condicionan casos» (`docs/Plan_Pruebas.md`) |
| D-5 | **Evidencia de las ejecuciones** | **Resuelta (2026-12-01): confirmada.** El criterio 2 (push a `main`) se obtiene con la integración del propio Pull Request de F0-02, decidida por el usuario; el criterio 3 con un Pull Request de prueba que no se integra |

Quedan fuera de las dudas, por estar excluidos, la protección de ramas, la matriz de sistemas, la cobertura mínima y cualquier otra automatización. Los detalles de implementación (permisos del flujo, tiempo máximo, caché de dependencias, fijación de versiones de las acciones) se resuelven en el plan técnico y se presentan al usuario allí si requieren decisión.
