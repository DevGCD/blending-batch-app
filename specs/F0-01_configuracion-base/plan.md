# Plan técnico «Configuración base y marco de pruebas» (trabajo F0-01)

## Estado y referencia a la especificación

**Aprobada e implementada.** Se omite el historial de aprobaciones de esta edición pública.

- Especificación: `specs/F0-01_configuracion-base/spec.md` (criterios de aceptación 1 a 21; los
  criterios 19 a 21 incorporan las decisiones P-2 a P-5, P-7 y P-9 de este plan).
- Trabajo del backlog: **F0-01**. Casos del plan de pruebas: P0-001 a P0-004 y P0-107 a P0-111.
- Fecha: 2026-11-23.
- Ruta de este archivo: el encargo indicaba `specs/F0-01/plan.md`, pero la carpeta vigente es
  `specs/F0-01_configuracion-base/` (decisión D-4 de la especificación). Se creó junto a `spec.md`
  y el usuario lo aprobó (P-1).
- **Decisiones del usuario del 2026-11-23** (ver «Decisiones», al final): P-1 a P-9 aprobadas con la
  propuesta del plan. El usuario indicó incorporar a la especificación las que completan puntos que no
  cubría (normalización de `APP_ENV`, `APP_ENV` comentada en el ejemplo, origen de `APP_NAME`, ubicación
  de `.env`, líneas sin valor, `pytest.ini`, `app.state.settings`); se hizo en `spec.md`, con los
  criterios 19 a 21.

## Resumen de la solución

Se añade un módulo de configuración (`app/config.py`) que, en un único punto, lee las variables de
entorno y un `.env` opcional, valida el perfil y los secretos y entrega un objeto de configuración
inmutable. `app/main.py` (raíz de composición) lo carga al importarse: si la configuración es
inválida, la aplicación no se crea. Se agrega un marco de pruebas con pytest que cubre la
configuración, `/health`, el arranque por subproceso y la consistencia de `.env.example`.

Decisiones de diseño (todas **propuestas**, salvo que se indique la fuente):

- **Sin librerías nuevas de configuración.** Se usan `python-dotenv` (existente) para leer el archivo
  sin tocar el entorno global, y la biblioteca estándar para el modelo. No se usa `pydantic-settings`
  (no aprobada en DP-05) ni validación de Pydantic, porque sus errores repiten el valor recibido y
  podrían exponer secretos (criterio 6).
- **Función pura y parametrizable.** `load_settings(environ, env_file)` recibe el entorno y la ruta
  del `.env` como argumentos. Así las pruebas controlan ambos y nunca leen el `.env` real de quien las
  ejecuta (criterio 7), sin variables ni modos de prueba dentro del código de producción.
- **Hexagonal y SOLID, proporcional.** La configuración es infraestructura de la raíz de composición
  (diseño §3.3, §4). No se crean puertos ni capas: solo hay un lector y un consumidor. Los módulos
  futuros recibirán los valores que necesiten por parámetro y no importarán `config.py` directamente
  (inversión de dependencias, sin costo hoy).
- **Errores propios, sin valores.** `ConfigurationError` construye su mensaje solo con nombres de
  variables y valores válidos del perfil, nunca con valores recibidos.

## Módulos y archivos que se crearán o modificarán

| Archivo | Acción | Situación actual | Contenido |
|---|---|---|---|
| `app/config.py` | Crear | No existe | `Profile`, `Settings`, `ConfigurationError`, `load_settings`, constantes `ENV_VARIABLE_NAMES` y `SECRET_VARIABLE_NAMES` |
| `app/main.py` | Modificar | Existe: FastAPI con `GET /health` | Cargar la configuración al importarse; `/health` conserva su respuesta |
| `requirements.txt` | Modificar | Existe, versiones fijas | Añadir `pytest`, `pytest-cov`, `httpx` y sus dependencias transitivas |
| `.env.example` | Modificar | Existe: `APP_ENV`, `APP_NAME` | Marcadores de las variables que lee `config.py` |
| `.env` | Crear (local, ignorado) | No existe | Copia del ejemplo con valores de desarrollo, sin credenciales |
| `README.md` | Modificar | Existe | Comando de pruebas, creación de `.env`, nota de `--cov` informativo |
| `pytest.ini` | Crear | No existe | `testpaths = tests`; `pythonpath = .` [propuesta, ver P-8] |
| `tests/conftest.py` | Crear | No existe | Fixtures de entorno controlado y de subproceso |
| `tests/unit/test_config.py` | Crear | No existe | Pruebas de `load_settings` |
| `tests/unit/test_env_example.py` | Crear | No existe | Consistencia entre `config.py` y `.env.example` |
| `tests/integration/test_health.py` | Crear | No existe | `GET /health` con la aplicación importada |
| `tests/integration/test_startup.py` | Crear | No existe | Importación y Uvicorn en subprocesos |

No se crean `app/modules/`, `app/shared/` ni `tests/security/` (criterio 13; diseño §4). No se tocan
`.gitignore` (ya cubre `.env`), `docs/` ni `specs/` salvo lo indicado en «Orden de implementación».

## Flujo de datos y responsabilidades

### Configuración por ambiente

| Perfil | Cómo se selecciona | `.env` | `SECRET_KEY` |
|---|---|---|---|
| `development` (por defecto) | `APP_ENV` real ausente o `development` | Se lee si existe; su ausencia no es error | Opcional: sin definir si falta, está vacía o solo tiene espacios |
| `test` | `APP_ENV=test` real | Se lee si existe; su ausencia no es error | Igual que `development` |
| `production` | `APP_ENV=production` real | **No se lee** aunque exista | Obligatoria; vacía o solo espacios cuenta como faltante |

Fuente de cada regla: spec «Comportamiento esperado» 3 y «Reglas, validaciones y errores»; perfiles y
`SECRET_KEY` según D-1.

### Algoritmo de `load_settings(environ=None, env_file=Path(".env"))`

1. `environ` ausente → usa `os.environ`. Se toma una copia de solo lectura; no se modifica el entorno.
2. **Perfil:** se lee `APP_ENV` solo de `environ`. Ausente → `development`. Valor no válido →
   `ConfigurationError` que nombra `APP_ENV` y lista `development`, `test`, `production` (sin repetir
   el valor recibido). El valor se normaliza antes de compararlo: se recortan los espacios laterales y
   no se distingue entre mayúsculas y minúsculas (P-2, aprobada); `Production` y ` production ` son válidos.
3. **Archivo:** si el perfil es `development` o `test`, `env_file` no es `None` y el archivo existe, se
   leen sus pares con `dotenv_values(..., interpolate=False)` (sin cargar nada al entorno global; se
   ignoran claves sin valor). **Sin interpolación:** por defecto `dotenv_values` expande `${VARIABLE}`
   consultando `os.environ`, lo que haría depender el resultado del equipo y no del `environ` recibido
   (criterio 7). Con `interpolate=False`, un valor como `${HOME}` se lee literalmente. Con `production`
   no se abre el archivo.
4. **Mezcla:** los valores del archivo se completan con los de `environ`; **gana el entorno real**
   (criterio 7). El `APP_ENV` del archivo se descarta: el perfil ya se decidió en el paso 2
   (criterio 17).
5. **Secretos:** `SECRET_KEY` se normaliza: ausente, vacío o solo con espacios → «sin definir» (`None`).
   Con `production` y sin definir → `ConfigurationError` que nombra `SECRET_KEY` (criterios 3 y 4).
   En `development` y `test` queda `None`, sin clave por defecto (criterio 18).
6. **Resultado:** `Settings(app_env, app_name, secret_key)` inmutable. `secret_key` se excluye de
   `repr` para que un registro accidental del objeto no la exponga.

Cada validación acumula los nombres de las variables con problema y se lanza una sola
`ConfigurationError` al final, para que el mensaje nombre todo lo faltante.

### Variables

| Variable | Tipo | Perfiles | Obligatoriedad | Valor sin definir | En `.env.example` |
|---|---|---|---|---|---|
| `APP_ENV` | `development`, `test`, `production` | Todos | No (por defecto `development`) | `development` | Línea comentada con nota («se define en el entorno; se ignora en `.env`») (P-3) |
| `APP_NAME` | Texto; vacío o en blanco → valor por defecto | Todos | No | `App_Web Blending` | `App_Web Blending` (P-4) |
| `SECRET_KEY` | Texto secreto | Todos | Solo en `production` | `None` | Vacío (marcador) |

No se añade ninguna variable de base de datos, almacenamiento, correo ni Graph (spec «Excluido»).

### Cómo se evita exponer secretos

- Los mensajes de `ConfigurationError` se arman solo con nombres de variables y el listado de perfiles
  válidos; nunca con valores recibidos.
- No se usa la validación de Pydantic para la configuración (repite el valor en sus errores).
- `Settings.secret_key` tiene `repr=False`; no se registra el objeto ni se imprime en el arranque.
- Los secretos se identifican en una constante (`SECRET_VARIABLE_NAMES`), que usan el modelo y la
  prueba de `.env.example` (marcadores vacíos para secretos).
- `.env` sigue ignorado por Git (`.gitignore` existente); `.env.example` no contiene credenciales.
- Las pruebas buscan un valor secreto no vacío y distinguible en el error y en la salida (criterio 6).

### `app/main.py` (raíz de composición)

Al importarse llama a `load_settings()` y guarda el resultado en `app.state.settings` (P-9, aprobada).
Si falla, la importación lanza `ConfigurationError` y Uvicorn termina con código distinto de cero con
el mensaje en la salida de error (criterio 3). El título de la aplicación y el campo `application` de
`/health` toman su valor de `settings.app_name` (P-4, aprobada). Con el valor por defecto la respuesta
es idéntica a la actual (`status: ok`, `application: App_Web Blending`), de modo que el criterio 1 se
mantiene.

## Cambios de persistencia y migraciones

No aplica. No hay base de datos en este trabajo (F0-03).

## Interfaces o contratos necesarios

```text
app/config.py
  Profile                      Enumeración: development | test | production
  Settings                     Dato inmutable: app_env, app_name, secret_key (repr oculto)
  ConfigurationError           Excepción; atributo con los nombres de variables afectadas
  load_settings(environ=None, env_file=Path(".env")) -> Settings
  ENV_VARIABLE_NAMES           Nombres que la configuración lee
  SECRET_VARIABLE_NAMES        Subconjunto secreto
```

Es la única interfaz nueva. No se define un puerto: no hay una segunda implementación ni frontera
externa que lo justifique (maestro §8.1; diseño §3.1).

## Permisos y tratamiento de errores

- **Permisos:** no aplica. No hay usuarios ni autenticación; `/health` sigue público.
- **Errores:**

| Situación | Tratamiento |
|---|---|
| Perfil inválido | `ConfigurationError` nombrando `APP_ENV` y los perfiles válidos |
| `SECRET_KEY` faltante, vacía o en blanco en `production` | `ConfigurationError` nombrando `SECRET_KEY` |
| `.env` ausente en `development` o `test` | Sin error |
| Línea de `.env` sin valor o no interpretable | Se ignora, sin error (P-7; criterio 20) |
| Cualquier error | Importación de `app.main` falla; Uvicorn termina con código distinto de cero |

## Pruebas o revisiones vinculadas a cada criterio de aceptación

Marco: **pytest** (con `pytest-cov` instalado, sin umbral) y el `TestClient` de FastAPI (requiere
`httpx`). Organización: `tests/unit/` (lógica sin proceso externo) y `tests/integration/` (aplicación
importada y subprocesos).

Aislamiento: las pruebas unitarias pasan siempre `environ` y `env_file` explícitos (temporales). Las de
integración importan `app.main` con `monkeypatch` sobre el entorno y `chdir` a un directorio temporal,
y las de subproceso construyen un entorno mínimo propio (variables imprescindibles de Windows y
`PYTHONPATH` a la raíz del repositorio) con `cwd` temporal. Así ningún `.env` real interviene.

| Criterio | Verificación prevista | Archivo / método | Caso del plan |
|---|---|---|---|
| 1 | `GET /health` → 200 y cuerpo `{"status": "ok", "application": "App_Web Blending"}` | `integration/test_health.py` | P0-001 |
| 2 | Subproceso con solo `APP_ENV=development` importa `app.main` con código 0 (sin variables de base de datos, correo ni almacenamiento) | `integration/test_startup.py` | P0-001 |
| 3 | `production` sin `SECRET_KEY`: `load_settings` lanza el error con `SECRET_KEY`; subproceso de importación y de Uvicorn terminan con código ≠ 0 y el nombre en la salida de error; `development` y `test` sin ella se crean | `unit/test_config.py`, `integration/test_startup.py` | P0-002 |
| 4 | Valores `""` y `"   "` con `production` → mismo error que el criterio 3 | `unit/test_config.py` (parametrizada) | P0-002 |
| 5 | `APP_ENV=staging` → error que lista los tres perfiles; la aplicación no se crea | `unit/test_config.py`, `integration/test_startup.py` | P0-002 |
| 6 | Valor secreto no vacío y distinguible ausente en el mensaje del error, en `repr(Settings)` y en la salida estándar y de error del subproceso | `unit/test_config.py`, `integration/test_startup.py` | P0-002 |
| 7 | Con `.env` temporal y variable real en conflicto, gana la real; un conftest garantiza `chdir` temporal y una prueba comprueba que no se resuelve el `.env` del repositorio. Caso de aislamiento: `.env` con `SECRET_KEY=${VARIABLE_DE_PRUEBA}`, `VARIABLE_DE_PRUEBA` con un valor en `os.environ` (vía `monkeypatch`) y otro distinto en el `environ` recibido: el resultado es el texto literal `${VARIABLE_DE_PRUEBA}` y nunca el valor de ninguno de los dos | `unit/test_config.py` | P0-107 |
| 8 | Cada nombre de `ENV_VARIABLE_NAMES` aparece en `.env.example` (como línea activa o, para `APP_ENV`, como línea comentada); los secretos con valor vacío; ningún valor tiene aspecto de credencial | `unit/test_env_example.py` | P0-108 |
| 9 | Revisión: `git check-ignore -v .env`, `git ls-files .env` (sin salida) y lectura de `.env.example` | Manual, evidencia EV-D | P0-003 |
| 10 | Revisión del diff de `requirements.txt`: tres dependencias directas con versión fija; el resto, transitivas | Revisión, EV-D | P0-109 |
| 11 | `py -3.14 -m venv` en directorio temporal; `pip install -r requirements.txt` sin errores | Manual, EV-M | P0-109 |
| 12 | `.\.venv\Scripts\python.exe -m pytest` desde la raíz; todas pasan; el README lo documenta | Manual, EV-M | P0-004 |
| 13 | Revisión del árbol: no existen `app/modules/`, `app/shared/` ni carpetas vacías | Revisión, EV-D | P0-111 |
| 14 | Copiar el ejemplo a `.env`; `git status`/`git ls-files` no lo muestran; la aplicación se importa con él (sin mostrar valores) | Manual, EV-M | P0-110 |
| 15 | Búsqueda del nombre anterior en el repositorio: solo la nota del historial del maestro | Revisión, EV-D | P0-111 |
| 16 | Matriz perfil × `.env` presente/ausente: `production` no lo lee; `development` y `test` sí, y su ausencia no falla | `unit/test_config.py` (parametrizada) | P0-107 |
| 17 | `.env` con `APP_ENV=production` y entorno real sin `APP_ENV` → perfil `development`. Además, `Production` y ` production ` del entorno real se aceptan como `production` (P-2) | `unit/test_config.py` | P0-107 |
| 18 | `SECRET_KEY` ausente, vacía o en blanco en `development` y `test` → `None`, sin valor por defecto | `unit/test_config.py` (parametrizada) | P0-002 |
| 19 | `Production`, ` production ` y `TEST` se aceptan como perfiles (`unit/test_config.py`); con `APP_NAME` ausente o en blanco, título y `/health` usan `App_Web Blending`, y con un valor definido usan ese valor (`integration/test_health.py`) | `unit/test_config.py`, `integration/test_health.py` | P0-107, P0-001 |
| 20 | `.env` temporal con una línea sin valor y una no interpretable junto a variables válidas: no hay error y las demás variables se leen | `unit/test_config.py` | P0-107 |
| 21 | `.env.example` contiene `APP_ENV` comentada con nota (`unit/test_env_example.py`); la aplicación importada expone `app.state.settings` con los valores esperados (`integration/test_health.py`); el `.env` se resuelve desde el directorio de trabajo (`unit/test_config.py` con `chdir` temporal) | `unit/test_env_example.py`, `integration/test_health.py`, `unit/test_config.py` | P0-108, P0-001, P0-107 |

Cobertura de criterios: **21 de 21** con verificación prevista. Los resultados se registrarán en
`docs/Plan_Pruebas.md` (sección 6) al ejecutar; no se registra nada en este plan. Con la única
variable secreta actual, el caso «un secreto válido y otro faltante» de la especificación no se puede
ejercitar; su protección queda cubierta por la prueba del criterio 6 con un perfil inválido y un
secreto presente.

### Comandos de ejecución

```powershell
# Todas las pruebas (comando único documentado en el README)
.\.venv\Scripts\python.exe -m pytest

# Con cobertura, solo informativa (sin umbral; D-5)
.\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing

# Instalación en entorno limpio (criterio 11)
py -3.14 -m venv <directorio-temporal>
<directorio-temporal>\Scripts\python.exe -m pip install -r requirements.txt
```

## Dependencias estrictamente necesarias

| Dependencia | Estado | Justificación |
|---|---|---|
| `pytest` | Aprobada (DP-05); se añade | Marco de pruebas (NFR-11 base, criterio 12) |
| `pytest-cov` | Aprobada (DP-05); se añade | Medición informativa de cobertura (D-5); instalada pero sin umbral |
| `httpx` | Aprobada (DP-05); se añade | Requerida por `TestClient` de FastAPI para probar `/health` |
| `python-dotenv` | Ya existe (1.2.4) | Lectura de `.env` sin modificar el entorno global |

Transitivas esperadas (se fijan como las existentes): `pluggy`, `iniconfig`, `packaging`, `pygments`,
`coverage`, `httpcore` y `certifi`, entre las que `pip` resuelva. Las versiones concretas **no se
fijan en este plan**: se obtienen al instalar en el entorno virtual y se añaden a `requirements.txt` solo
las líneas nuevas. No se agrega ninguna otra dependencia (ni `pydantic-settings`).

## Orden de implementación y dependencias

Trabajo sin dependencias previas en el backlog. Precondición práctica: decisión P-6 (base de trabajo).

1. **Preparar la rama** de implementación: integrar antes los cambios documentales pendientes (P-6,
   aprobada). El usuario indicó que primero se elaboran el plan y las tareas, y luego se ejecuta.
2. **Dependencias:** instalar `pytest`, `pytest-cov` y `httpx` en `.venv`; añadir a `requirements.txt` solo
   las líneas nuevas (criterios 10 y 11).
3. **Marco de pruebas:** `pytest.ini` y `tests/conftest.py`; comprobar que `pytest` se ejecuta.
4. **Prueba de `/health` actual** (caracterización de la conducta existente): protege el criterio 1 antes
   de tocar `main.py`.
5. **Configuración, primero las pruebas:** `tests/unit/test_config.py` (criterios 3–7, 16–18) y después
   `app/config.py` hasta que pasen.
6. **Integración en `app/main.py`** y `tests/integration/test_startup.py` (criterios 2, 3, 5, 6).
7. **`.env.example`** con los marcadores y `tests/unit/test_env_example.py` (criterio 8).
8. **`.env` local** copiado del ejemplo (criterio 14).
9. **README:** comando de pruebas, creación de `.env`, `--cov` informativo (criterio 12).
10. **Verificaciones manuales y revisiones:** criterios 9–15 (P0-003, P0-004, P0-109 a P0-111) con
    evidencia sin secretos.
11. **Entrega:** resumen de cambios, pruebas ejecutadas y pendientes; registro en
    `docs/Plan_Pruebas.md` si el usuario lo autoriza; auditoría de Codex.

## Riesgos concretos y decisiones pendientes

### Riesgos

- **Importación con efecto:** `app.main` valida al importarse; cualquier prueba que lo importe debe fijar
  antes el entorno. Se mitiga con el fixture de `conftest.py` y limpiando `sys.modules['app.main']`.
- **Subprocesos en Windows:** un entorno completamente vacío puede impedir que Python arranque
  (faltan variables del sistema). Se mitiga pasando solo las imprescindibles.
- **`.env` relativo al directorio de trabajo:** si se ejecuta Uvicorn desde otra carpeta no se encontraría
  `.env` (en `development` no es error, pero se ignorarían sus valores). Se documenta en el README: ejecutar
  desde la raíz del repositorio. Ver P-5.
- **Mensajes con acentos** en consolas cp1252: pueden verse mal pero no fallan; no afectan los criterios.
- **Salida de Uvicorn:** el mensaje llega como parte del rastreo de la excepción en la salida de error; el
  criterio solo exige que el nombre de la variable aparezca allí y que el código sea distinto de cero.

### Decisiones

Decisiones del usuario del 2026-11-23.

| ID | Tema | Estado y decisión |
|---|---|---|
| P-1 | Ruta del plan y estado de la especificación | **Aprobada.** El plan queda en `specs/F0-01_configuracion-base/`; la aprobación de la especificación se registró en su campo Estado y las decisiones P-2 a P-5, P-7, P-8 y P-9 se incorporaron a `spec.md` (criterios 19 a 21) por indicación del usuario |
| P-2 | Normalización de `APP_ENV` | **Aprobada.** Recortar espacios y no distinguir mayúsculas; cualquier otro valor es inválido |
| P-3 | `APP_ENV` en `.env.example` | **Aprobada.** Línea comentada con nota; la prueba del criterio 8 acepta comentadas para `APP_ENV` |
| P-4 | Origen del nombre | **Aprobada.** `config.py` lee `APP_NAME` (por defecto `App_Web Blending`) y `main.py` la usa en el título y `/health` |
| P-5 | Ubicación del `.env` | **Aprobada.** Relativa al directorio de trabajo (raíz del repositorio al ejecutar) |
| P-6 | Base de trabajo | **Aprobada.** Integrar los cambios pendientes antes de implementar; primero se elaboran el plan y las tareas, y después se ejecuta |
| P-7 | `.env` con formato inválido | **Aprobada.** Se ignoran las líneas sin valor o no interpretables (comportamiento de `dotenv_values`), sin error |
| P-8 | `pytest.ini` | **Aprobada.** Crearlo con `testpaths` y `pythonpath` |
| P-9 | `app.state.settings` | **Aprobada.** Guardar la configuración ahí |
