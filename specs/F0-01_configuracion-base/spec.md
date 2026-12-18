# Especificación «Configuración base y marco de pruebas» (trabajo F0-01)

## Estado

**Aprobada e implementada.** Se omite el historial de aprobaciones de esta edición pública.

- Nombre de la especificación: **Configuración base y marco de pruebas**.
- Trabajo del backlog: **F0-01** (`docs/Roadmap.md`), estado en el backlog: `PENDIENTE`.
- Fecha: 2026-11-23. Actualizada el mismo día con las respuestas del usuario a D-1 a D-5 (ver «Dudas y decisiones») y con las correcciones A-1 a A-4 de la auditoría (lectura de `.env`, definición de «arrancar», `SECRET_KEY` fuera de producción y trazabilidad con el plan).

## Objetivo

Dejar la base mínima sobre la que se construyen los demás trabajos de la Fase 0: lectura de
configuración en un único punto con fallo claro si falta algo obligatorio, un marco de pruebas
funcionando con pruebas reales, y las dependencias de pruebas ya aprobadas incorporadas.

## Referencias a requisitos del maestro

| Identificador | Cómo se relaciona con este trabajo |
|---|---|
| NFR-04 | «Sin secretos en el repositorio»: `.env.example` solo con marcadores; `.env` ignorado |
| NFR-11 (base) | Existe un marco de pruebas con un comando único. La ejecución en cada commit (CI) es F0-02; el 90 % de cobertura del motor de cálculo es de la Fase 1 |

Decisiones y diseño aplicables (no son requisitos del maestro): DP-01 (Python 3.14.6, resuelta),
DP-05 (dependencias aprobadas, resuelta), diseño §3.2, §4 (organización del código), §10.1
(configuración) y §10.2 (secretos).

Casos del plan de pruebas (`docs/Plan_Pruebas.md`) que verifican este trabajo:
P0-001 a P0-004 y P0-107 a P0-111 (estos últimos agregados al plan para cubrir los criterios que
los primeros no cubrían). P0-005 a P0-007 (CI) son de F0-02.

## Alcance y exclusiones

### Por qué este trabajo
Es el único del backlog sin dependencias ni decisiones pendientes: F0-02 a F0-07 dependen de
él (directa o indirectamente) y no necesita IT, servidor propio ni n8n.

### Estado actual (comprobado en el repositorio)

| Elemento | Existe | Falta |
|---|---|---|
| `app/main.py` con FastAPI y `GET /health` | Sí | Prueba automática del endpoint |
| `requirements.txt` (FastAPI, Pydantic, Uvicorn, python-dotenv y sus dependencias) | Sí | pytest, pytest-cov y httpx (aprobados en DP-05) |
| `.env.example` con `APP_ENV` y `APP_NAME` (ya con el nombre `App_Web Blending`) | Sí | Marcadores de las variables nuevas que lea `config.py` |
| `.env` local de la aplicación | No | Crearlo a partir de `.env.example` (no versionado) |
| `.gitignore` excluye `.env`, `.env.*` (salvo `.env.example`), `data/`, `backups/` | Sí | — |
| `pytest.ini` | No | Crearlo con la configuración mínima de pruebas [plan P-8] |
| `app/config.py` | No | Lectura única de configuración con validación |
| `tests/` | No | Carpeta y pruebas |
| Comando de pruebas documentado | No | Sección en `README.md` |

### Incluido
1. Dependencias aprobadas en DP-05 que este trabajo necesita, agregadas a `requirements.txt` con
   versión fija, como el resto del archivo: `pytest`, `pytest-cov` y `httpx` (esta última la exige
   el cliente de pruebas de FastAPI y ya está aprobada).
2. `app/config.py`: lectura única de la configuración a partir de variables de entorno (y de `.env`
   en desarrollo), con validación al arrancar.
3. Integración de la configuración en el arranque de la aplicación: la configuración queda
   disponible en `app.state.settings` [plan P-9] y el título de la aplicación y el campo
   `application` de `/health` toman su valor de `APP_NAME` [plan P-4].
4. Carpeta `tests/` con pruebas de `/health` y de la configuración, y `pytest.ini` [plan P-8].
5. `.env.example` como referencia, con marcadores de las variables que `config.py` lea
   (`APP_ENV` como línea comentada con una nota, porque se define en el entorno y se ignora en
   `.env`) [plan P-3].
6. Archivo `.env` local de la aplicación, creado a partir del ejemplo, con valores de desarrollo y
   sin credenciales reales. Está ignorado por Git y no se versiona.
7. `README.md` con el comando de pruebas y la indicación de crear `.env` desde `.env.example`.

### Excluido
Base de datos y migraciones (F0-03), integración continua (F0-02), módulos de negocio, puertos y
adaptadores, frontend, Docker y despliegue. No se crean carpetas vacías: `app/modules/` y
`app/shared/` se crean cuando exista el primer código que las necesite (diseño §4). No se agregan
variables de base de datos, almacenamiento, correo ni Graph: las declara el trabajo que las usa.

## Actores y permisos

No hay usuarios de la aplicación ni autenticación en este trabajo (llegan en F0-04 y F0-08). El
único actor es la persona que desarrolla y ejecuta la aplicación y las pruebas. `/health` sigue
siendo público.

## Comportamiento esperado

1. **Arranque con configuración válida.** La aplicación se crea y `GET /health` responde 200 con
   el mismo contenido que hoy.
2. **Momento y forma del fallo.** La configuración se valida al crear la aplicación, es decir, al
   importar `app.main` (que es también lo que hace Uvicorn al iniciarla). Con una configuración
   inválida **no se crea la aplicación**: la importación falla con un error de configuración que
   nombra la variable afectada y, al iniciarla con Uvicorn, el proceso termina con código distinto
   de cero mostrando ese mensaje en la salida de error. El mensaje no incluye valores secretos.
3. **Origen de los valores [propuesta aplicada por decisión del mantenedor, A-1].**
   - El perfil (`APP_ENV`) se toma **solo de las variables de entorno reales**; un `APP_ENV`
     escrito en `.env` no se tiene en cuenta.
   - Con perfil `development` o `test`, si existe un archivo `.env`, se leen de él las demás
     variables; si no existe, no es un error.
   - Con perfil `production`, el archivo `.env` **no se lee** aunque exista (los secretos de
     producción viven fuera del repositorio, diseño §10.2).
   - Una variable de entorno real prevalece sobre el valor de `.env`.
   - El archivo `.env` se busca relativo al directorio de trabajo desde el que se ejecuta la
     aplicación (la raíz del repositorio) [plan P-5].
   - En `.env` se ignoran las líneas sin valor o que no se pueden interpretar; no producen error
     [plan P-7].
4. **Normalización de `APP_ENV`** [plan P-2]. Antes de validarlo se recortan los espacios laterales
   y no se distingue entre mayúsculas y minúsculas: `Production` y ` production ` equivalen a
   `production`.
5. **Pruebas.** Un único comando ejecuta todas las pruebas del repositorio.

## Reglas, validaciones y errores

| Situación | Resultado |
|---|---|
| `APP_ENV` ausente | Se usa `development` [propuesta; coincide con `.env.example`] |
| `APP_NAME` ausente, vacía o solo con espacios | Se usa `App_Web Blending` [plan P-4] |
| Líneas de `.env` sin valor o no interpretables | Se ignoran, sin error [plan P-7] |
| `APP_ENV` con un valor fuera de los perfiles válidos (`development`, `test`, `production`) | Error al arrancar que nombra `APP_ENV` y lista los valores válidos |
| `SECRET_KEY` ausente con `APP_ENV=production` | Error al arrancar que nombra la variable; no imprime ningún valor |
| `SECRET_KEY` ausente, vacía o solo con espacios en `development` o `test` | Se permite; la configuración la expone como **sin definir** (sin valor), sin ninguna clave por defecto. Cada trabajo que la use decide qué hacer cuando no esté definida (A-3) |
| `SECRET_KEY` vacía o solo con espacios con `APP_ENV=production` | Se trata como faltante: error al arrancar |
| `.env` ausente con perfil `development` o `test` | No es un error |
| `.env` presente con perfil `production` | No se lee |
| Hay un secreto válido y falta otro | El error nombra solo la variable faltante; el valor del válido no aparece |
| Variable no usada por la aplicación presente en el entorno | Se ignora |

Los mensajes de error no contienen valores de ninguna variable marcada como secreta.

## Criterios de aceptación

| N.º | Criterio | Verificación | Caso del plan |
|---|---|---|---|
| 1 | Con configuración válida, `GET /health` responde 200 con los mismos campos que hoy (`status` y `application`) | Prueba automática | P0-001 |
| 2 | Con configuración válida, la aplicación arranca sin necesitar ninguna variable ajena a este trabajo (base de datos, correo, almacenamiento) | Prueba automática | P0-001 |
| 3 | Con `APP_ENV=production` y sin `SECRET_KEY`, no se crea la aplicación: la importación de `app.main` falla con un error de configuración que nombra `SECRET_KEY`, y iniciada con Uvicorn el proceso termina con código distinto de cero y el mensaje en la salida de error. En `development` y `test` se crea sin ella | Prueba automática (importación y proceso en subprocesos) | P0-002 |
| 4 | Un `SECRET_KEY` vacío o con solo espacios con `APP_ENV=production` se trata como faltante (mismo resultado que el criterio 3) | Prueba automática | P0-002 |
| 5 | Con `APP_ENV` fuera de los perfiles válidos, no se crea la aplicación y el error lista los valores válidos | Prueba automática | P0-002 |
| 6 | Los mensajes de error y la salida capturada del arranque no contienen el valor de ningún secreto presente. La comprobación usa valores no vacíos y distinguibles (por ejemplo, un texto único que no aparezca en los mensajes normales). Los valores vacíos o solo con espacios no se buscan en la salida: su verificación es el criterio 4 (se tratan como faltantes y el mensaje nombra la variable) | Prueba automática: valores conocidos y búsqueda en el error y en la salida capturada | P0-002 |
| 7 | Una variable de entorno real prevalece sobre `.env`, y las pruebas no leen el `.env` real de quien las ejecuta | Prueba automática con entorno controlado | P0-107 |
| 8 | Toda variable que `config.py` lee figura en `.env.example` con un marcador que no es una credencial real | Prueba automática de consistencia y revisión de contenido | P0-108 |
| 9 | `.env` está ignorado por Git y no hay credenciales reales versionadas | Revisión documental (`git check-ignore`, revisión de `.env.example`) | P0-003 |
| 10 | `requirements.txt` incluye directamente `pytest`, `pytest-cov` y `httpx` con versión fija y no añade otras dependencias directas fuera de DP-05 (las transitivas que `pip` requiera se fijan igual que las existentes) | Revisión documental | P0-109 |
| 11 | En un entorno virtual limpio con Python 3.14, `pip install -r requirements.txt` termina sin errores | Prueba manual con evidencia | P0-109 |
| 12 | Un único comando, documentado en `README.md`, ejecuta todas las pruebas y todas pasan | Prueba manual con evidencia | P0-004 |
| 13 | No se crean carpetas ni capas vacías (`app/modules/`, `app/shared/`) | Revisión del árbol de archivos | P0-111 |
| 14 | Existe un `.env` local creado desde `.env.example`, ignorado por Git (no aparece en `git status` ni en `git ls-files`), sin credenciales reales, y la aplicación arranca usándolo | Prueba manual con evidencia (sin mostrar valores) | P0-110 |
| 15 | `.env.example` define `APP_NAME=App_Web Blending` y ningún documento ni archivo del repositorio usa el nombre anterior (el cambio se realizó con el maestro v2.13; se revisa, no se construye en este trabajo) | Revisión documental (búsqueda del nombre anterior; solo se admite la nota del historial de revisiones del maestro) | P0-111 |
| 16 | Con `APP_ENV=production` el archivo `.env` no se lee aunque exista; con `development` o `test` se lee, y su ausencia no es un error | Prueba automática con entorno controlado | P0-107 |
| 17 | Un `APP_ENV` escrito solo en `.env` no cambia el perfil | Prueba automática con entorno controlado | P0-107 |
| 18 | En `development` y `test`, `SECRET_KEY` ausente, vacía o con solo espacios queda «sin definir», sin clave por defecto | Prueba automática | P0-002 |
| 19 | [plan P-2, P-4] `APP_ENV` se acepta sin distinguir mayúsculas ni espacios laterales (`Production`, ` production `). Con `APP_NAME` ausente o en blanco, el título y `/health` usan `App_Web Blending`; con un valor definido, usan ese valor | Prueba automática | P0-001, P0-107 |
| 20 | [plan P-7] Una línea de `.env` sin valor o no interpretable se ignora y no produce error ni afecta a las demás variables | Prueba automática con `.env` temporal | P0-107 |
| 21 | [plan P-3, P-5, P-9] `.env.example` incluye `APP_ENV` como línea comentada con nota; el archivo `.env` se busca en el directorio de trabajo; la configuración queda en `app.state.settings` | Prueba automática y revisión de contenido | P0-108, P0-001 |

## Ejemplos relevantes

**Normal.** `APP_ENV=development`, sin `SECRET_KEY` → la aplicación se crea, `SECRET_KEY` queda sin
definir y `GET /health` devuelve `{"status": "ok", "application": "App_Web Blending"}`.

**Límite.** `APP_ENV=production` con `SECRET_KEY=` (vacío) o `SECRET_KEY=   ` → se trata como
faltante y falla el arranque nombrando `SECRET_KEY`.

**Producción.** `APP_ENV=production` y un `.env` con `SECRET_KEY=abc` en el directorio → `.env` no se
lee; sin `SECRET_KEY` en el entorno real, falla el arranque nombrando `SECRET_KEY`.

**Error.** `APP_ENV=staging` → no arranca; el error indica que `APP_ENV` debe ser `development`,
`test` o `production`. Con `SECRET_KEY=abc123` también presente, el texto `abc123` no aparece en el error.

**Aislamiento.** Existe un `.env` local con `SECRET_KEY` en el equipo de quien desarrolla; la prueba
de «falta el secreto en producción» elimina esa variable del entorno controlado y sigue fallando
como corresponde.

## Dudas y decisiones pendientes

Decisiones del usuario del 2026-11-23. No quedan dudas abiertas de este trabajo.

| ID | Tema | Estado y decisión |
|---|---|---|
| D-1 | Perfiles y secretos obligatorios | **Resuelta.** De acuerdo con la propuesta: perfiles `development`, `test` y `production`; `SECRET_KEY` obligatoria solo en `production` |
| D-2 | Variables de `.env.example` y archivo `.env` | **Resuelta.** `.env.example` es solo un ejemplo de referencia; se crea un `.env` local para la aplicación (no versionado). Cada trabajo agrega las variables que use |
| D-3 | Nombre de la aplicación | **Resuelta.** El nombre es **App_Web Blending**. Se sustituyó el nombre anterior en el maestro (v2.13, fuente, diagramas y documento generado) y en `.env.example`. Con el valor por defecto, `/health` y el título no cambian; el origen del nombre pasó a `APP_NAME` [plan P-4] |
| D-4 | Identificador de la carpeta | **Resuelta.** Carpeta `specs/F0-01_configuracion-base/` (identificador del backlog más el nombre de la especificación). Decisión del usuario del 2026-11-23, que reemplaza la anterior (`specs/F0-01/`) |
| D-5 | Cobertura | **Resuelta.** De acuerdo: `pytest-cov` instalada, sin umbral; `--cov` solo informativo en el README |
