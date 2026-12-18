# Plan técnico «Integración continua» (trabajo F0-02)

## Estado y referencia a la especificación

**Aprobada e implementada.** Se omite el historial de aprobaciones de esta edición pública.

- Especificación: `specs/F0-02_integracion-continua/spec.md` (criterios de aceptación 1 a 12), **aprobada por el mantenedor** tras la auditoría de Codex (sin hallazgos). La aprobación quedó registrada en el campo Estado de `spec.md`.
- Trabajo del backlog: **F0-02**. Casos del plan de pruebas: P0-005, P0-006 y P0-007.
- Fecha: 2026-12-01.
- **Decisiones acordadas** (fuente): DP-17, GitHub Actions (usuario, 2026-12-01; diseño §11.1 y §12, backlog F0-02 y §7); Python 3.14 y eventos «Pull Requests hacia `main` y pushes a `main`» (alcance aprobado, 2026-12-01); D-1 ejecutor Linux, D-2 serie 3.14, D-3 a D-5 (spec, 2026-12-01). Lo demás de este plan son propuestas, **aprobadas el 2026-12-01 como P-2 a P-11** (ver «Decisiones»).

## Resumen de la solución

Un único archivo de flujo de GitHub Actions, `.github/workflows/ci.yml`, con un solo trabajo que, en un ejecutor Linux, obtiene el repositorio, prepara Python 3.14, instala `requirements.txt` y ejecuta `python -m pytest`, el mismo comando del README. No se escribe código de aplicación, no se cambian pruebas y no se añaden dependencias. Las etapas son pasos separados para que el registro distinga un fallo de instalación de una prueba rota (criterio 5). El flujo declara permisos de solo lectura y un límite de tiempo, y no hace referencia a secretos.

Principios: sin matriz, sin caché, sin herramientas ni acciones adicionales a las dos estrictamente necesarias (obtener el código y preparar Python); sin PostgreSQL, despliegue ni conexiones a Graph o n8n; sin protección de ramas ni umbral de cobertura.

## Módulos y archivos que se crearán o modificarán

| Archivo | Acción | Situación actual | Contenido |
|---|---|---|---|
| `.github/workflows/ci.yml` | Crear | No existe `.github/` | El flujo descrito más abajo |
| `README.md` | Modificar | Existe; documenta el comando local de pruebas | Sección breve «Integración continua»: cuándo se ejecuta, qué ejecuta, dónde ver el resultado y qué se comprueba en GitHub frente a en local (criterio 11) |
| `docs/Plan_Pruebas.md` | Modificar **solo con autorización** del usuario, al ejecutar | Existe (P0-005 a P0-007 `NO_EJECUTADA`) | Ejecuciones reales con URL y revisión, marcadas como remotas o locales (criterio 11) |
| `docs/Roadmap.md` | Solo con autorización posterior a la aceptación | — | Estado de F0-02 |
| `tests/conftest.py` | **No se modifica en este plan.** Ver R-1 y P-9 | Entorno mínimo de subprocesos con variables de Windows | Solo si la ejecución real en Linux lo demuestra necesario y el usuario lo autoriza |

No se crean ni cambian `app/`, `requirements.txt`, `pytest.ini` ni pruebas. La rama temporal de P0-005 contiene un archivo de prueba que **nunca se integra** (ver «Comprobación controlada de P0-005»).

## Flujo de datos y responsabilidades

### Definición del flujo (propuesta; sin código en este plan)

| Elemento | Valor propuesto | Fuente |
|---|---|---|
| Archivo | `.github/workflows/ci.yml`; nombre visible «CI» | Propuesta P-2 |
| Eventos | `pull_request` con rama base `main`; `push` a la rama `main` | **Acordado** (alcance aprobado) |
| Excluidos | Otros eventos, ejecución manual, programada, ramas distintas de `main` sin Pull Request | Spec «Comportamiento» 1 |
| Ejecutor | `ubuntu-24.04` | Linux **acordado** (D-1); versión concreta, propuesta P-3 |
| Trabajo | Uno solo, «pruebas» | Propuesta |
| Permisos | `contents: read` a nivel de flujo; ningún otro | Propuesta P-6 |
| Límite de tiempo | 10 minutos para el trabajo | Propuesta P-7 |
| Concurrencia, matriz, caché, variables de entorno propias, `secrets.*` | **No se usan** | Spec «Excluido»; criterios 7, 8 y 10 |

### Pasos del trabajo, en orden

| N.º | Paso (nombre visible) | Responsabilidad | Qué muestra o falla |
|---|---|---|---|
| 1 | Obtener el repositorio | Acción oficial `actions/checkout`, con `persist-credentials: false` | Falla si no se puede clonar. Sin `.env`, sin `.venv`: parte de una copia limpia (criterio 7) |
| 2 | Preparar Python | Acción oficial `actions/setup-python` con `python-version: "3.14"` | Falla si no existe Python 3.14 (spec «Reglas»): no continúa con otra versión |
| 3 | Registrar revisión y versión | Comando que imprime `python --version`, el evento, el SHA ejecutado y, solo en `pull_request`, el SHA de la cabeza (ver P-4) | Hace visibles el commit y la versión en el registro (criterio 6) |
| 4 | Instalar dependencias | `python -m pip install -r requirements.txt`. Nada más se instala | Un fallo aquí es un fallo de instalación, no de pruebas (criterio 5) |
| 5 | Ejecutar pruebas | `python -m pytest` desde la raíz, igual que el README (criterio 12). Sin opciones adicionales: pytest ya lista en el resumen las pruebas fallidas con su mensaje | Un fallo aquí es una prueba rota (criterios 3 y 4) |

Notas de diseño:
- **Aislamiento.** El ejecutor de GitHub parte limpio: sin `.env`, sin `.venv`, sin variables de la aplicación (`APP_ENV`, `APP_NAME`, `SECRET_KEY`). Además, `tests/conftest.py` ya elimina esas variables y trabaja en un directorio temporal. El flujo no define ninguna variable de entorno propia. `pytest.ini` ya fija `testpaths` y `pythonpath`, de modo que el comando no necesita configuración extra.
- **Token automático.** `actions/checkout` usa el token que GitHub genera para cada ejecución (`GITHUB_TOKEN`); no es un secreto del repositorio ni una credencial de producción. Con `contents: read` solo permite leer. Se declara así para que la revisión del criterio 7 distinga entre «no hay `secrets.*`» y la existencia de ese token automático.
- **Revisión probada en Pull Requests.** Por defecto, `actions/checkout` en un `pull_request` obtiene el commit de **fusión** simulada entre la rama y `main`, no el último commit de la rama. Se propone dejarlo así (es lo que se integraría) y que el paso 3 imprima siempre el SHA ejecutado (`GITHUB_SHA`) y el nombre del evento (`GITHUB_EVENT_NAME`), y **solo cuando el evento es `pull_request`** añada el SHA de la cabeza de la rama (`github.event.pull_request.head.sha`). Ese campo pertenece únicamente al evento de Pull Request: en un `push` a `main` no existe y no se imprime; allí el SHA ejecutado (`GITHUB_SHA`) es el commit empujado. Así la evidencia del criterio 6 queda completa en ambos eventos (hallazgo H-01 de Codex, corregido).
- **Una prueba que falla no cancela la visibilidad.** El estado fallido del trabajo se muestra en el Pull Request y en el commit sin configuración adicional.

### Acciones externas y fijación de versiones (P-5)

Solo dos, ambas oficiales de GitHub y estrictamente necesarias: `actions/checkout` y `actions/setup-python`. Estrategia propuesta: **fijar cada acción al SHA completo de un commit** de una versión estable publicada, con un comentario con la etiqueta de esa versión (por ejemplo `# v6`), y no a una etiqueta móvil. Los SHA y las versiones vigentes **se consultan al implementar** en el repositorio de cada acción; este plan no los fija porque no se han verificado y no se inventan. Alternativa más simple: etiqueta mayor oficial. No se configura actualización automática (Dependabot): está fuera del alcance aprobado; la actualización de las acciones es manual.

## Cambios de persistencia y migraciones

No aplica. No hay base de datos (F0-03) ni cambios de datos.

## Interfaces o contratos necesarios

Ninguna interfaz de código. El contrato externo del flujo es:

- **Entrada:** un evento `pull_request` hacia `main` o `push` a `main`.
- **Salida:** una ejecución en la pestaña Actions de GitHub con conclusión satisfactoria o fallida, mostrada como estado del Pull Request y del commit; su registro contiene, por paso, la salida del comando.
- **Dependencia del repositorio:** `requirements.txt` y `pytest.ini` tal como existen.

## Permisos y tratamiento de errores

- **Permisos:** solo lectura del contenido (`contents: read`). No escribe en el repositorio, no crea comentarios ni estados adicionales, no accede a secretos. Los Pull Requests de ramas en bifurcaciones reciben un token de solo lectura por defecto; no es un caso previsto (repositorio personal), pero el diseño no lo rompe.
- **Errores:**

| Situación | Tratamiento |
|---|---|
| Prueba rota | El paso 5 falla; ejecución fallida; el registro nombra la prueba y el mensaje |
| Fallo de `pip install` | El paso 4 falla; ejecución fallida; no se ejecutan pruebas |
| Python 3.14 no disponible | El paso 2 falla; no se usa otra versión |
| Trabajo que no termina | Se cancela a los 10 minutos (P-7) y se informa como fallo |
| Advertencias de pytest (p. ej. Starlette/`httpx`) | No hacen fallar la ejecución |
| Ejecución en rama sin Pull Request | No se dispara (comportamiento esperado, criterio D-3) |

## Compatibilidad de las pruebas actuales con el ejecutor Linux

Revisión estática de `tests/` y `pytest.ini` frente a un ejecutor Linux (**no se ha ejecutado nada en Linux**; la compatibilidad se confirma solo con una ejecución real, ver R-1):

| Aspecto revisado | Resultado | Evaluación |
|---|---|---|
| `.env` real | Las pruebas no lo leen: el fixture automático de `conftest.py` elimina las variables de la aplicación y hace `chdir` a un directorio temporal; las de `.env` usan archivos temporales | Compatible. En el ejecutor tampoco existe |
| Rutas locales | `conftest.py` y `test_env_example.py` usan `Path(__file__).resolve()` relativo al repositorio; ningún `C:\`, barra invertida ni `.venv` en `tests/` | Compatible |
| Ejecutable de Python | Los subprocesos usan `sys.executable`, no `.\.venv\Scripts\python.exe` | Compatible |
| Codificación | Lecturas y escrituras con `encoding="utf-8"`; subprocesos con `PYTHONIOENCODING=utf-8` | Compatible |
| Fin de línea | El índice de Git guarda LF (los archivos del equipo local son CRLF); `splitlines()` los trata igual | Compatible |
| `requirements.txt` | Tiene BOM UTF-8 y CRLF en el equipo local; `pip` los admite. Incluye `colorama`, inocua en Linux | Probable compatible; se confirma en la ejecución |
| **Entorno mínimo de subprocesos** (`subprocess_env`) | Copia solo `SYSTEMROOT`, `SYSTEMDRIVE`, `WINDIR`, `TEMP` y `TMP` (variables de Windows) más `PYTHONPATH`. **En Linux ninguna existe, el entorno del subproceso queda con solo `PYTHONPATH` y las variables pasadas**: sin `PATH`, `HOME` ni `LD_LIBRARY_PATH` | **Dependencia de Windows identificada.** Tal como está se ejecuta en Linux, pero se desconoce si pasa (R-1). Las pruebas afectadas son las 14 de `tests/integration/test_startup.py` |
| Ruedas de dependencias para Python 3.14 en Linux | `pydantic_core`, `httptools`, `watchfiles`, `PyYAML`, `coverage`, entre otras, se instalaron en Windows como ruedas | Se desconoce la disponibilidad de ruedas para Linux con 3.14 (R-2); se confirma en el paso 4 |

No se cambia ningún requisito ni ninguna prueba en este plan. Si la ejecución real falla por el entorno mínimo, el ajuste se presenta al usuario antes de hacerlo (P-9).

## Pruebas o revisiones vinculadas a cada criterio de aceptación

Se distinguen **tres tipos de verificación** y no se confunden en los informes:
- **Local:** se ejecuta en el equipo de quien desarrolla, sin GitHub. Sirve para preparar; no prueba el flujo remoto.
- **Validación del archivo del flujo:** lectura y comprobación estática de `.github/workflows/ci.yml`; no demuestra que el flujo se ejecute.
- **Ejecución real en GitHub:** una ejecución de Actions con su URL y la revisión probada. Es la única evidencia de los criterios remotos.

| Criterio | Local | Validación del flujo | Ejecución real en GitHub | Caso |
|---|---|---|---|---|
| 1 PR correcto → satisfactoria | `python -m pytest` pasa en el equipo (referencia del criterio 12) | Eventos y pasos presentes | **PR A** (el de la implementación): ejecución satisfactoria; EV-M con URL de la ejecución, SHA ejecutado (fusión) y SHA de la cabeza del PR, versión de Python, conclusión y estado en el PR | P0-006 |
| 2 push a `main` | — | Evento `push` a `main` presente | Ejecución disparada por la integración de PR A, que decide el usuario (D-5); URL y SHA resultante | P0-006 |
| 3 prueba rota → fallida y visible | — | — | **PR B** (comprobación controlada): ejecución fallida, estado visible en el PR y en su commit; el PR no se integra | P0-005 |
| 4 causa identificable | — | — | Extracto del registro de PR B: identificador de la prueba y mensaje de la aserción | P0-005 |
| 5 instalación frente a pruebas | — | Los pasos «Instalar dependencias» y «Ejecutar pruebas» son distintos y se nombran así | En PR B el paso de instalación aparece correcto y falla solo el de pruebas. **El fallo de instalación no se provoca** (spec «Ejemplos») | P0-005 |
| 6 commit y versión visibles | — | El paso 3 imprime versión y SHA | Registro de PR A y PR B: versión de Python (`Python 3.14.x`) y SHA; la cabecera de pytest también la muestra | P0-005, P0-006 |
| 7 sin secretos ni archivos locales | `git grep -n -E "secrets\.|vars\.|\.env" -- .github` sin coincidencias de secretos; `.env` y `.venv` no versionados | Revisión: sin `secrets.*`, sin variables propias, permisos `contents: read` (EV-D) | PR A satisfactoria sobre una copia limpia | P0-007, P0-006 |
| 8 pruebas sin archivos locales, variables ni conexiones | Revisión de `tests/` (ver tabla de compatibilidad) | El flujo no define variables de entorno | PR A satisfactoria con el entorno limpio del ejecutor | P0-007 |
| 9 Python 3.14 y solo `requirements.txt` | — | `python-version: "3.14"`; único paso de instalación `pip install -r requirements.txt` | Versión visible en el registro de PR A | P0-006, P0-007 |
| 10 sin elementos excluidos | — | Revisión del archivo: sin despliegue, Graph, n8n, PostgreSQL, matriz, caché, cobertura ni protección de ramas (EV-D) | — | P0-007 |
| 11 README y registro distinguen local y remoto | Lectura del README | — | — | P0-007 |
| 12 mismo número de pruebas | `python -m pytest` local: número de pruebas aprobadas de la misma revisión | — | Resumen final del registro de PR A; se comparan ambos números (95 en F0-01; si cambió, se informa el real) | P0-006 |

Cobertura de criterios: **12 de 12** con verificación prevista. Los resultados se registrarán en `docs/Plan_Pruebas.md` (sección 6.2) solo con autorización del usuario; no se registra nada en este plan.

### Validación local del archivo del flujo (propuesta P-8)

Comprobación puntual, sin prueba permanente ni herramientas nuevas: cargar el archivo con `PyYAML` (ya en `requirements.txt`) y comprobar por escrito en la evidencia que contiene los eventos, el ejecutor, `permissions`, `timeout-minutes` y los cinco pasos esperados; y `git grep` para los patrones del criterio 7. Esto valida la sintaxis YAML y la estructura, pero **no** la semántica de GitHub Actions: esta solo se comprueba con la ejecución real. No se añade `actionlint` ni ninguna prueba que lea el flujo.

### Comprobación controlada de P0-005 (prueba rota deliberada)

Objetivo: obtener una ejecución fallida real, con su registro, sin que la prueba rota llegue a `main`. **Se hace después de integrar PR A**, de modo que el flujo ya existe en `main` y el PR de prueba contiene un solo archivo (P-10).

1. **Rama temporal.** A partir de `main` actualizado, crear `ci/f0-02-prueba-fallo`. Un solo cambio: añadir `tests/unit/test_ci_fallo_deliberado.py` con una prueba cuyo único contenido es una aserción que falla con el mensaje «fallo deliberado F0-02 (no integrar)». No se toca ningún otro archivo.
2. **Comprobación local previa.** `python -m pytest tests/unit/test_ci_fallo_deliberado.py` falla en el equipo (confirma que la prueba falla y por qué).
3. **Pull Request B hacia `main`** (criterio 3). Se abre como **borrador** (GitHub no permite integrar un borrador sin marcarlo antes como listo) y con el título «NO INTEGRAR — comprobación P0-005». Esa es la salvaguarda: **no se activa protección de ramas** (fuera del alcance). Nadie salvo el usuario integra; Claude no integra Pull Requests (`CLAUDE.md`).
4. **Observar y registrar.** Ejecución fallida: URL, SHA ejecutado (fusión) y SHA de la cabeza del PR, versión de Python, el paso que falla (pruebas, con instalación correcta), el nombre de la prueba y el mensaje (criterios 3 a 6).
5. **Retirar.** Cerrar PR B **sin integrar** y borrar la rama remota y la local. La ejecución fallida queda en el historial de Actions como evidencia; no se borra.
6. **Comprobar el estado correcto después.** (a) `main` no contiene `tests/unit/test_ci_fallo_deliberado.py` (`git ls-tree`/`git log -- <archivo>` sin resultados en `main`); (b) la rama no existe en `origin`; (c) la última ejecución sobre `main` es satisfactoria y su URL y SHA se anotan; (d) en el equipo, `python -m pytest` en `main` sigue pasando con el mismo número de pruebas que antes.

Cada paso que escribe en GitHub (push de la rama, abrir y cerrar Pull Requests, borrar ramas) lo autoriza el usuario por separado. Si `gh` no está disponible (hoy **no está instalado** en este equipo), se hace desde la interfaz web de GitHub.

## Orden de implementación y dependencias

F0-02 depende de F0-01 (completada, integrada en `main`) y de DP-17 (resuelta). No bloquea a F0-03 a F0-13.

1. **Preparar la rama** de implementación (propuesta P-11) y decidir cómo se integran la especificación, este plan y el ajuste del plan de pruebas, hoy sin commit. Autorización del usuario.
2. **Crear `.github/workflows/ci.yml`** según la tabla de pasos; consultar entonces las versiones y SHA de las dos acciones (P-5).
3. **Validación local del archivo** (P-8) y `git grep` de secretos (criterios 7, 9 y 10).
4. **Comprobación local:** `python -m pytest`; anotar el número de pruebas (criterio 12).
5. **README:** sección «Integración continua» (criterio 11).
6. **Subir la rama y abrir PR A** (autorización del usuario). Observar la ejecución: si es satisfactoria, registrar la evidencia (criterios 1, 6, 7, 8, 9, 12). Si falla por el entorno Linux (R-1, R-2), **detenerse y presentar el fallo** con el registro antes de cambiar nada (P-9).
7. **Integración de PR A** por el usuario (D-5); registrar la ejecución del push a `main` (criterio 2).
8. **P0-005:** comprobación controlada de arriba (criterios 3 a 6), con su retirada y la comprobación posterior.
9. **Revisión documental** de los criterios 7, 9, 10 y 11 (P0-007).
10. **Entrega:** resumen de cambios, ejecuciones con URL y revisión, y pendientes; registro en `docs/Plan_Pruebas.md` si el usuario lo autoriza; auditoría de Codex.

## Riesgos concretos y decisiones pendientes

### Riesgos

- **R-1. Entorno mínimo de los subprocesos en Linux.** Con solo `PYTHONPATH`, un `python` instalado por `actions/setup-python` puede necesitar `LD_LIBRARY_PATH` para encontrar su biblioteca compartida, y los procesos hijos pueden fallar al arrancar; además se pierden `PATH` y `HOME`. Es una hipótesis **sin verificar**: no hay Linux, WSL ni Docker disponibles en este equipo para ensayar. Se verifica con PR A. Mitigación: tratarlo como hallazgo de la ejecución, presentarlo con el registro y proponer el ajuste mínimo a `conftest.py` (copiar también las variables necesarias del entorno del ejecutor) solo con autorización (P-9).
- **R-2. Ruedas de dependencias para 3.14 en Linux.** Si alguna no existe, `pip` intentaría compilarla y el paso 4 podría fallar o tardar. Se verifica con PR A; no se anticipa ninguna mitigación sin ver el registro.
- **R-3. Duración.** Local, la suite tarda unos 24 s en Windows; con instalación en el ejecutor se esperan pocos minutos. El límite de 10 min deja margen (P-7).
- **R-4. Prueba rota integrada por accidente.** PR B contiene una prueba que falla; si se integrara, `main` quedaría con pruebas rojas. Mitigaciones: borrador, título explícito, rama de un solo archivo e integración solo por el usuario; la verificación posterior (a) lo detecta.
- **R-5. Comprobaciones remotas no ejecutadas.** Hasta que existan PR A y PR B reales, los criterios 1 a 6 quedan **pendientes**, no aprobados. Una ejecución local no los sustituye.
- **R-6. Dependencia de la plataforma.** Los nombres de acciones y versiones pueden cambiar; la fijación al SHA evita cambios inesperados y obliga a actualizar a mano.
- **R-7. Rama de trabajo actual.** Hoy se está en `spec/F0-02-ci` con cambios sin commit (spec, plan y el ajuste de `Plan_Pruebas.md`); ver P-11.

### Decisiones

**Aprobadas por el mantenedor (P-2 a P-11, con las propuestas indicadas).** Ninguna se ha aplicado todavía: la implementación no ha comenzado.

| ID | Tema | Propuesta | Estado |
|---|---|---|---|
| P-1 | Aprobación de la spec y autorización de planificar | Registradas el 2026-12-01 | **Hecha** (usuario) |
| P-2 | Archivo y nombre del flujo | `.github/workflows/ci.yml`, nombre «CI» | **Aprobada** (2026-12-01) |
| P-3 | Etiqueta del ejecutor | `ubuntu-24.04` (versión concreta, reproducible) en lugar de `ubuntu-latest` | **Aprobada** (2026-12-01) |
| P-4 | Revisión probada en Pull Requests | Dejar el comportamiento por defecto (commit de fusión); imprimir siempre el SHA ejecutado y el evento, y el SHA de la cabeza solo en `pull_request` (corregido por H-01) | **Aprobada** (2026-12-01) |
| P-5 | Acciones y fijación | `actions/checkout` y `actions/setup-python`, fijadas al SHA completo con comentario de versión; SHA y versiones consultados al implementar; sin Dependabot | **Aprobada** (2026-12-01) |
| P-6 | Permisos | `contents: read` a nivel de flujo | **Aprobada** (2026-12-01) |
| P-7 | Límite de tiempo | 10 minutos | **Aprobada** (2026-12-01) |
| P-8 | Validación del archivo | Comprobación puntual con PyYAML y `git grep`; sin prueba permanente ni `actionlint` | **Aprobada** (2026-12-01) |
| P-9 | Si las pruebas fallan en Linux por el entorno mínimo | Detenerse, presentar el registro y proponer el ajuste mínimo a `tests/conftest.py`; no tocarlo sin autorización | **Aprobada** (2026-12-01) |
| P-10 | Momento de la comprobación de P0-005 | Después de integrar PR A, desde `main`, con un PR borrador de un solo archivo. Alternativa: antes, desde la rama de implementación (el PR contendría todo el cambio y el riesgo R-4 es mayor) | **Aprobada** (2026-12-01) |
| P-11 | Ramas y commits | Rama de implementación `feature/F0-02-ci`; los documentos de F0-02 hoy sin commit (spec, plan y ajuste del plan de pruebas) se llevan a `main` por Pull Request antes o junto con la implementación, como en F0-01. Decide el usuario | **Aprobada** (2026-12-01) |
