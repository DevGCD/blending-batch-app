# Plan técnico «Acceso a datos y migraciones» (trabajo F0-03)

## Estado y referencia a la especificación

**Aprobada e implementada.** Se omite el historial de aprobaciones de esta edición pública.

- Especificación: `specs/F0-03_acceso-datos/spec.md`.
- Convención: **[A]** decisión acordada (con su fuente); **[P]** propuesta de este plan. Las propuestas PL-1 a PL-6 fueron aceptadas el 2026-12-02; las demás marcadas [P] se aprueban con el plan.

## Resumen de la solución

- SQLAlchemy síncrono sobre psycopg 3, con Alembic [A: DP-05]. Motor creado al primer uso y liberado al cerrar la aplicación [P].
- Una clase de ruta transaccional confirma o revierte antes de enviar la respuesta [P para A: D-1].
- Migración base vacía [A: P-5].
- Bases temporales creadas por una credencial de pruebas sin privilegios de administración [P].
- PostgreSQL 18 en un proyecto Compose propio del servidor propio, en loopback, con túnel SSH [A: diseño §5.1; la versión es P].
- Servicio PostgreSQL temporal en la CI [A: spec §7].

### Dependencias

Resueltas el 2026-12-02 con `pip install --dry-run` para Python 3.14 en `win_amd64` y en Linux `x86_64` (`manylinux`), junto con el `requirements.txt` actual. **La instalación y la ejecución no se han probado.**

| Línea en `requirements.txt` [P] | Motivo | Distribución para 3.14 |
|---|---|---|
| `SQLAlchemy==2.1.9` | DP-05 (serie 2.1) | Binaria `cp314` en ambos sistemas |
| `alembic==1.20.1` | DP-05 | Python puro |
| `psycopg==3.3.9` | DP-05 | Python puro |
| `psycopg-binary==3.3.9` | DP-05 (variante binaria; incluye libpq) | Binaria `cp314` en ambos sistemas |
| `tzdata==2026.6` | Spec D-6 | Pura |
| `Mako==1.4.3`, `MarkupSafe==3.0.4` | Transitivas de Alembic; el archivo fija también las transitivas | `MarkupSafe` binaria `cp314` |

`requirements.txt` conserva su codificación actual (UTF-8 con BOM y CRLF).

## Módulos y archivos que se crearán o modificarán

| Archivo | Cambio | Responsabilidad |
|---|---|---|
| `app/config.py` | Modificar | Añadir `DATABASE_URL` |
| `app/main.py` | Modificar | Raíz de composición: registrar el acceso a datos y liberar el motor al cerrar (lifespan) |
| `app/shared/__init__.py` | Crear | Paquete |
| `app/shared/database.py` | Crear | Motor, fábrica de sesiones, tiempos límite, errores sin credenciales, liberación del pool |
| `app/shared/transaction.py` | Crear | Ruta transaccional y dependencia que entrega la sesión de la petición |
| `app/shared/clock.py` | Crear | Reloj del sistema y reloj fijo para pruebas |
| `app/shared/timezones.py` | Crear | Validación de zona y conversión a America/Chicago |
| `app/shared/types.py` | Crear | Tipo de columna `timestamptz` que rechaza fechas sin zona |
| `alembic.ini` | Crear | Configuración de Alembic, **sin URL** |
| `migrations/env.py`, `migrations/script.py.mako`, `migrations/versions/0001_base.py` | Crear | Entorno y revisión base |
| `deploy/dev-db/compose.yaml` | Crear | Proyecto de la base de desarrollo |
| `deploy/dev-db/provision.sh` | Crear | Roles, bases y permisos; el mismo script en servidor propio y CI |
| `.gitattributes` | Crear | `*.sh text eol=lf`: con `core.autocrlf=true` un script con CRLF fallaría en Linux |
| `tests/support/temp_database.py` | Crear | Validar privilegios; crear, preparar y eliminar bases temporales |
| `tests/support/database_settings.py` | Crear | Captura de la configuración de pruebas |
| `tests/conftest.py` | Modificar | Aislar `DATABASE_URL` y `TEST_DATABASE_URL`; fixtures de base |
| `tests/unit/`, `tests/integration/` | Crear y modificar | Ver «Pruebas» |
| `.env.example` | Modificar | `DATABASE_URL=` y `TEST_DATABASE_URL=` vacías, con comentario |
| `requirements.txt` | Modificar | Dependencias de la tabla anterior |
| `.github/workflows/ci.yml` | Modificar | Servicio y preparación de PostgreSQL |
| `README.md` | Modificar | Instrucciones (spec §8) |
| `docs/Plan_Pruebas.md` | Modificar | Solo la sección 6, al ejecutar |

`app/shared/` se justifica porque lo usarán `auth` y `audit` (diseño §4); no se crean puertos ni repositorios, que no tienen todavía consumidor.

## Flujo de datos y responsabilidades

### Configuración [P salvo indicación]

| Variable | La lee | Regla |
|---|---|---|
| `DATABASE_URL` | `app/config.py` | Obligatoria en `production`; opcional en `development` y `test` [A: D-3]. Forma `postgresql+psycopg://usuario:clave@host:puerto/base` |
| `TEST_DATABASE_URL` | Solo las pruebas | Credencial de pruebas apuntando a la base de mantenimiento `postgres`. La aplicación no la lee. Nunca se sustituye por `DATABASE_URL` [A: P-1] |

- `DATABASE_URL` se añade a `ENV_VARIABLE_NAMES` y `SECRET_VARIABLE_NAMES`; en `Settings` lleva `repr=False`.
- Se conservan las reglas de F0-01 [A]: perfil solo desde el entorno, `.env` solo fuera de producción, el entorno prevalece, valor en blanco igual a ausente.
- En `production` se comprueba primero `SECRET_KEY` y después `DATABASE_URL`, con errores separados: así no cambian los mensajes que ya prueba F0-01.
- El formato de la URL se valida al crear el motor, no al arrancar: en `development` una variable no usada no impide arrancar.
- Las pruebas obtienen `TEST_DATABASE_URL` mediante la captura descrita a continuación.

### Captura de la configuración de pruebas [F003-PL01]

El aislamiento actual de `tests/conftest.py` borra variables (también `APP_ENV`) y cambia de directorio antes de cada prueba. Por eso la configuración de pruebas se captura **una sola vez, al iniciar la sesión de pytest** (`pytest_configure`), antes de que actúe cualquier fixture:

1. Se lee el `APP_ENV` original del proceso, con las mismas reglas de normalización de la aplicación.
2. Si es `production`, no se abre `.env`, no se toma `TEST_DATABASE_URL` y no se conecta; la captura queda marcada como prohibida y cualquier fixture de base falla [A: P-3].
3. En otro caso, `TEST_DATABASE_URL` se toma del entorno y, si falta, del `.env` de la raíz del repositorio (ruta absoluta). El entorno prevalece; un valor en blanco cuenta como ausente. No se usa `DATABASE_URL` [A: P-1].
4. El resultado se guarda en un objeto inmutable de la sesión, con la URL fuera de su `repr`. Las fixtures usan solo ese objeto; no vuelven a leer el entorno.

El aislamiento sigue borrando `APP_ENV`, `DATABASE_URL` y `TEST_DATABASE_URL` para las pruebas, sin afectar a lo capturado. La ausencia de `TEST_DATABASE_URL` no detiene la sesión: fallan las pruebas que necesitan base [A: D-4]. Las pruebas que cambian `APP_ENV` para otros fines no alteran la captura.
- **Pruebas de F0-01 que se ajustan** [A: D-3]: las que arrancan o cargan `production` con éxito reciben una `DATABASE_URL` ficticia; `test_nombres_de_variables` y `test_env_example.py` incorporan las variables nuevas.

### Protección de credenciales [P]
- Un error al interpretar la URL o al conectar se convierte en un error propio con mensaje fijo, que nombra la variable y la causa general, **sin encadenar la excepción original** (`from None`): su texto puede repetir la cadena recibida.
- Motor con `echo=False` y `hide_parameters=True`.
- `alembic.ini` no contiene URL; `env.py` la toma de la configuración.
- Las pruebas usan una contraseña ficticia reconocible y la buscan en mensaje, traza, registros y `repr`.

### Motor [P]
Un motor por aplicación, con `pool_pre_ping=True`, tiempo límite de conexión de 5 s y de espera del pool de 10 s. Se crea al primer uso y se libera (`dispose`) en el cierre del lifespan. `/health` no lo toca [A].

### Sesión y transacción por petición

Una dependencia con `yield` no ve el código de estado de una respuesta **devuelta** (por ejemplo, un `JSONResponse` 400), y D-1 exige revertir en ese caso. Por eso [P] el control está en una subclase de `APIRoute`:

1. La dependencia `get_session` crea la sesión al primer uso y la guarda en el estado de la petición.
2. La ruta ejecuta el manejador y obtiene la respuesta aún sin enviar.
3. Si hubo excepción (incluidas `HTTPException` y las de validación): `rollback` y se relanza.
4. Si el estado es 400 o superior: `rollback` y se devuelve la respuesta.
5. En otro caso: `commit`, y solo si termina bien se devuelve la respuesta. Si falla: `rollback` y error 500.
6. En todos los casos (`finally`): se cierra la sesión y la conexión vuelve al pool.

Reglas: `get_session` en una ruta que no sea transaccional falla de inmediato, para que no existan escrituras sin confirmar en silencio. Las rutas con base se declaran con `def`; `commit`, `rollback` y `close` se ejecutan en el grupo de hilos para no bloquear. Las respuestas en flujo y las tareas en segundo plano con base quedan fuera: nada las usa.

### Fechas [P para A: NFR-08, spec §5]
- `clock.py`: `now()` devuelve un instante UTC con zona; el reloj fijo permite las pruebas (diseño §11.1).
- `types.py`: decorador sobre `DateTime(timezone=True)`. Al escribir rechaza fechas sin zona y convierte a UTC; al leer devuelve UTC, sea cual sea la zona de la sesión de base.
- `timezones.py`: `to_plant_time(instante)` con `ZoneInfo("America/Chicago")`; rechaza fechas sin zona. Casos: los cuatro de la especificación.

## Cambios de persistencia y migraciones

### Migración base
- Revisión `0001_base`, sin revisión anterior, con `upgrade` y `downgrade` vacíos [A: P-5]. No crea tablas, tipos ni extensiones.
- Lo único que aparece en la base es `alembic_version`, que crea Alembic.
- Aplicar: `python -m alembic upgrade head`. Revertir: `python -m alembic downgrade base`.
- Verificación: base temporal vacía → aplicar → `alembic_version` contiene `0001_base` y no hay otras tablas → revertir → `alembic_version` sin filas → aplicar de nuevo.
- `env.py` usa la URL que le pase quien lo invoca (pruebas) y, si no hay, `DATABASE_URL`. Sin ella, termina con un error que nombra la variable.

### Bases y roles [P]

| Rol | Atributos | Uso |
|---|---|---|
| Administrador (`POSTGRES_USER`) | Superusuario | Solo preparación y mantenimiento. **Nunca** en `.env` ni en la aplicación |
| `appweb_dev` | `LOGIN`; sin `SUPERUSER`, `CREATEDB`, `CREATEROLE`, `REPLICATION`, `BYPASSRLS` ni membresías | Propietario de `appweb_dev`; aplicación y migraciones |
| `appweb_test` | `LOGIN CREATEDB`; sin `SUPERUSER`, `CREATEROLE`, `REPLICATION`, `BYPASSRLS` ni membresías | Crea y elimina bases temporales |

- `REVOKE CONNECT, TEMPORARY ON DATABASE appweb_dev FROM PUBLIC`: PostgreSQL concede esos permisos a `PUBLIC` por defecto.
- Cada base temporal recibe el mismo `REVOKE` justo después de crearse, para que `appweb_dev` no pueda usarla.
- Ningún rol es miembro de otro. Solo el propietario (o un superusuario) puede eliminar una base, de modo que `appweb_test` no puede eliminar las ajenas [A: P-2].
- La separación del rol que migra y el de la aplicación queda para F0-05 [A: spec D-10].

### Bases temporales [P]

**Identificación:** `appweb_test_<AAAAMMDDHHMMSS UTC>_<8 hexadecimales aleatorios>`. La fixture guarda en memoria el nombre y el `oid` de lo que creó.

**Controles antes de crear:**
1. El perfil no es `production` [A: P-3].
2. Existe `TEST_DATABASE_URL`; no hay respaldo [A: P-1].
3. El rol conectado supera la comprobación de privilegios [F003-PL02]: tiene `CREATEDB`; **no** tiene `SUPERUSER`, `CREATEROLE`, `REPLICATION` ni `BYPASSRLS`; y **no es miembro de ningún otro rol** (consulta de `pg_roles` y `pg_auth_members`). Se rechaza toda membresía: el rol de pruebas no necesita ninguna y así no hay que clasificar cuáles son privilegiadas.
4. El nombre cumple el patrón.

**Creación:** conexión en `autocommit` a `postgres`; `CREATE DATABASE … TEMPLATE template0` (permite ejecuciones simultáneas), con el nombre como identificador escapado.

**Desde que `CREATE DATABASE` termina**, un `try/finally` envuelve el `REVOKE`, las migraciones, la preparación y las pruebas [A: F003-S01]. El error original se conserva.

**Controles antes de eliminar:** el nombre es el que creó esta ejecución y cumple el patrón; el `oid` coincide; el propietario es el rol conectado. Si algo no coincide, no se elimina nada y se informa. No existe ninguna eliminación por patrón.

**Eliminación:** primero se libera el pool; después `DROP DATABASE … WITH (FORCE)` sobre esa única base. Si falla, se informa su nombre.

**Sin base disponible:** la fixture produce error, nunca omisión [A: D-4]. Las huérfanas se eliminan a mano según `README.md` [A: D-5].

## Interfaces o contratos necesarios

| Interfaz | Contrato |
|---|---|
| `get_session(request)` | Entrega la sesión de la petición; solo en rutas transaccionales. Quien la usa no llama a `commit` |
| Ruta transaccional | La declaran los routers que usen base (a partir de F0-04) |
| `Clock.now()` | Instante UTC con zona |
| `to_plant_time(instante)` | Mismo instante en America/Chicago; rechaza fechas sin zona |
| Tipo de columna de instante | Obligatorio para toda marca de tiempo |

No se añade ningún endpoint. El recorrido de prueba monta una aplicación propia con la ruta transaccional.

## Permisos y tratamiento de errores

| Situación | Tratamiento |
|---|---|
| `production` sin `DATABASE_URL` | No arranca; nombra la variable |
| Uso sin `DATABASE_URL` fuera de producción | Error que nombra la variable |
| URL mal formada, clave incorrecta, túnel cerrado | Error propio sin credenciales, en tiempo acotado |
| Excepción o respuesta 400 o superior | `rollback` y cierre |
| Fallo de `commit` | `rollback`, cierre y respuesta 500 |
| Fallo de migración o preparación de base temporal | Se informa y se elimina la base propia |
| Credencial de pruebas con privilegios de más o con alguna membresía, o sin `CREATEDB` | No se ejecuta `CREATE DATABASE`; las pruebas fallan y nombran la condición, sin credenciales |

### PostgreSQL de desarrollo en el servidor propio

**Versión [P]: PostgreSQL 18, imagen `postgres:18.7-trixie`.** Según la página oficial de versiones (consultada el 2026-12-02), la 19.0 se publicó el 2026-11-19, hace dos semanas; la 18 lleva más de un año, va por su revisión 18.7 y tiene soporte hasta noviembre de 2030; la 16, que mostraba el diagrama de despliegue del maestro hasta la v2.13, termina en noviembre de 2028. El maestro v2.14 (2026-12-02) ya muestra PostgreSQL 18. Desde la 18, el volumen se monta en `/var/lib/postgresql` (no en `…/data`). La misma imagen se usa en la CI.

**Compose [P]**

| Elemento | Valor |
|---|---|
| Proyecto | `appweb-devdb` |
| Red | `appweb-devdb-net`, de tipo puente, propia |
| Volumen | `appweb-devdb-data` |
| Publicación | `127.0.0.1:15432:5432` (nunca sin la dirección) |
| Recursos | 1 CPU, 768 MiB de memoria; registros 10 MB × 3 archivos |
| Reinicio | `unless-stopped` |
| Salud | `pg_isready -h 127.0.0.1 -U postgres -d postgres` (por TCP, para no dar por sano el servidor temporal de inicialización; usuario y base explícitos, corrección autorizada el 2026-12-03 durante F0-03-T04) |

**Credenciales [P]:** tres archivos de secreto en el servidor propio, fuera del repositorio (por ejemplo `<directorio-de-secretos>/`, directorio accesible solo para el administrador y archivos legibles por el usuario del contenedor), montados como secretos. El administrador usa `POSTGRES_PASSWORD_FILE`; `provision.sh` lee los otros dos sin pasarlos por la línea de órdenes. Contraseñas aleatorias sin caracteres que requieran codificación en una URL. El usuario las copia a su `.env`; no se pegan en conversaciones ni en evidencias.

**Preparación:** `provision.sh` se monta en `/docker-entrypoint-initdb.d`, que **solo se ejecuta con el volumen vacío**.

**Comprobaciones previas (solo lectura):** inventario de contenedores, proyectos Compose, redes, volúmenes y servicios; puertos en escucha; disco y memoria libres; que no existan ya los nombres propuestos ni nada en 15432. También que 15432 esté libre en la PC. Si algo difiere de la inspección del diseño §2.3, se detiene y se informa.

**Acceso SSH [P]**
- Usuario `<usuario-tunel>`: sin `sudo`, **fuera del grupo `docker`** (equivale a administrador), sin shell, con una clave propia.
- En `authorized_keys`: `restrict,port-forwarding,permitopen="127.0.0.1:15432"`.
- Archivo propio en `sshd_config.d` con `Match User <usuario-tunel>` y `AllowTcpForwarding local`. Se valida con `sshd -t` antes de recargar y con la sesión de administración abierta.
- Túnel: `ssh -N -L 127.0.0.1:15432:127.0.0.1:15432 <usuario-tunel>@<servidor>`.
- La administración de Docker la hace la cuenta administrativa que el usuario ya tiene.

**Verificación:** contenedor sano; puerto en escucha solo en `127.0.0.1`; conexión externa rechazada y por túnel correcta; permisos de los tres roles; persistencia tras recrear el contenedor; inventario posterior igual al previo más el proyecto nuevo.

**Recuperación si falla:** se detiene con `docker compose -p appweb-devdb down`. Si falló la inicialización, se elimina **solo** `appweb-devdb-data`, con autorización y tras confirmar que no tiene datos que conservar, y se repite. Se prohíben `docker system prune`, `volume prune`, reiniciar el servicio Docker y tocar otros proyectos. El cambio de SSH se revierte borrando su archivo y recargando.

### CI [P]

Cambios mínimos a `ci.yml`, sin tocar disparadores, permisos ni acciones fijadas:

1. `services.postgres` con la imagen `postgres:18.7-trixie`, contraseña de administrador **ficticia** escrita en el flujo, puerto `5432:5432` y comprobación de salud `pg_isready -h 127.0.0.1 -U postgres -d postgres` con reintentos: el trabajo no avanza hasta que esté sano.
2. Paso «Preparar roles»: ejecuta `deploy/dev-db/provision.sh` dentro del contenedor del servicio (el repositorio se obtiene después de arrancar el servicio, así que no puede montarse al inicio), con claves ficticias.
3. Paso de pruebas: `TEST_DATABASE_URL` hacia `localhost:5432` con `appweb_test`, y `python -m pytest -rs` para que el registro muestre cualquier omisión.

Sin `secrets.*`, SSH ni referencias al servidor propio. No se define `DATABASE_URL`: las pruebas no la necesitan.

## Pruebas o revisiones vinculadas a cada criterio de aceptación

**L** = local (con túnel); **V** = servidor propio; **G** = GitHub Actions. Todas están sin ejecutar.

| Criterio | Verificación prevista | Tipo | Dónde | Caso |
|---|---|---|---|---|
| 1 | Consulta contra una base temporal; segunda base cambiando solo la URL | Integración | L, G | P0-112 |
| 2 | Tres fallos de conexión; búsqueda de la clave ficticia | Unitaria e integración | L, G | P0-113 |
| 3 | Revisión de los archivos versionados y de `.env.example` | Revisión y `test_env_example.py` | L | P0-114 |
| 4 | Recorrido de prueba: éxito, excepción, 4xx, 5xx y fallo de commit; contadores del pool; `dispose` | Integración | L, G | P0-115 |
| 5 | Lectura desde otra conexión; orden entre commit y envío de la respuesta; fallo de commit con 500 | Integración | L, G | P0-116 |
| 6 | Aplicar, revertir y volver a aplicar | Integración | L, G | P0-008, P0-009 |
| 7 | Ejecuciones consecutivas y simultáneas; fallos de migración y preparación provocados | Integración | L, G | P0-010, P0-117 |
| 8 | Base ficticia ajena con nombre parecido; sin `TEST_DATABASE_URL`; `APP_ENV=production` desde el inicio de un proceso de pytest aparte, con un `.env` que tendría la URL: no se lee, no se conecta y no se crea nada | Unitaria e integración | L, G | P0-010, P0-118 |
| 9 | Intentos con `appweb_test`; la base de desarrollo no se intenta eliminar: se revisan propietario, privilegios y membresías | Manual | V | P0-119 |
| 10 | Tabla de prueba; sesión con otra zona; fecha sin zona | Integración | L, G | P0-011 |
| 11 | Los cuatro instantes de la especificación | Unitaria | L, G | P0-012 |
| 12 | Inspección de proyecto, red y volumen; dato tras recrear | Manual | V | P0-120 |
| 13 | Puertos en escucha; conexión externa y por túnel | Manual | V, L | P0-121 |
| 14 | Inventario previo y posterior | Manual | V | P0-122 |
| 15 | Revisión del flujo y del registro de una ejecución. Prueba de captura con la URL solo en el entorno del proceso, sin `.env` | Unitaria, revisión y manual | L, G | P0-123 |
| 16 | Pull Request de prueba rota, sin integrar | Manual | G | P0-124 |
| 17 | `/health` sin base; suite completa con las pruebas ajustadas | Integración | L, G | P0-125 |
| 18 | Seguir `README.md` desde un clon limpio | Manual | L, V | P0-126 |
| 19 | Arranque en subproceso por perfil | Unitaria e integración | L, G | P0-127 |
| 20 | Comando único con el túnel cerrado | Manual | L | P0-128 |

**Pruebas añadidas por los hallazgos**
- **Captura (F003-PL01):** en un proceso de pytest aparte, (a) con `TEST_DATABASE_URL` solo en el entorno, la fixture la recibe aunque el aislamiento haya borrado la variable; (b) con `APP_ENV=production` desde el inicio, la captura queda prohibida y no se crea ni elimina nada.
- **Privilegios (F003-PL02):** pruebas negativas de la validación con atributos simulados, una por cada condición (`SUPERUSER`, `CREATEROLE`, `REPLICATION`, `BYPASSRLS`, una membresía y falta de `CREATEDB`), comprobando que no se llega a ejecutar `CREATE DATABASE`. La credencial de pruebas no puede crear roles privilegiados; por eso una comprobación manual en el servidor propio con un rol temporal con `CREATEROLE`, y otro con una membresía, requiere autorización propia y se eliminan al terminar.

Las evidencias se registran en la sección 6 del plan de pruebas, indicando ambiente y commit. Una evidencia de un ambiente no sustituye a otra.

## Orden de implementación y dependencias

1. Dependencias, configuración y ajuste de las pruebas de F0-01.
2. Reloj, zonas horarias y tipo de instante, con sus pruebas unitarias (no necesitan base).
3. `compose.yaml`, `provision.sh`, `.gitattributes` y guía en `README.md`.
4. **Autorización remota.** Comprobaciones previas, preparación del servidor propio y del usuario SSH, túnel y verificación.
5. Acceso a datos, Alembic y bases temporales, con sus pruebas.
6. Sesión y transacción por petición, con sus pruebas.
7. CI y pruebas locales completas.
8. **Autorización.** Push y Pull Requests (ejecución correcta y fallida a propósito).
9. Recorrido de instrucciones, registro de evidencia y auditoría.

Los pasos 5 y 6 necesitan el 4 para probarse en local.

### Operaciones que requieren autorización explícita

| Operación | Efecto |
|---|---|
| Inventario y comprobaciones previas en el servidor propio | Solo lectura |
| Crear directorio y secretos, copiar archivos de despliegue | Escribe en el servidor propio |
| Descargar la imagen y levantar el proyecto | Consume disco y memoria; crea red, volumen y puerto |
| Crear `<usuario-tunel>`, su clave y la configuración de SSH; recargar `sshd` | Cambia el acceso al servidor |
| Recrear el contenedor (persistencia) o eliminar el volumen propio (recuperación) | Interrupción o pérdida de datos de desarrollo |
| Crear y eliminar roles temporales para las pruebas negativas de privilegios | Cambia roles de la base de desarrollo |
| Instalar dependencias en `.venv` | Cambia el entorno local |
| Commit, push y Pull Requests | Publica en GitHub |

Cada una se autoriza en su paso; aprobar este plan no las autoriza.

## Riesgos concretos y decisiones pendientes

### Decisiones aceptadas por el usuario el 2026-12-02

La columna «Alternativa» queda como registro de lo descartado. Aceptarlas no autoriza operaciones en el servidor propio ni modificar el diagrama del maestro. Esa actualización se autorizó aparte y quedó hecha el 2026-12-02: el maestro v2.14 muestra PostgreSQL 18.

| ID | Decisión | Alternativa descartada |
|---|---|---|
| PL-1 | PostgreSQL 18.7 en servidor propio y CI (resuelve la versión de spec D-7). El diagrama de despliegue del maestro decía 16; se actualizó desde sus fuentes, con autorización aparte, en la v2.14 | PostgreSQL 16, sin tocar el maestro |
| PL-2 | Puerto 15432 en servidor propio y PC; 1 CPU y 768 MiB (resto de D-7) | Otros valores |
| PL-3 | Usuario `<usuario-tunel>` con archivo propio en `sshd_config.d` (D-7) | Solo restricciones en `authorized_keys`, sin tocar `sshd`; permitiría además reenvíos inversos |
| PL-4 | Roles, `REVOKE`, nombres y controles de bases temporales; tiempos límite de 5 y 10 s (D-8) | — |
| PL-5 | Ruta transaccional como subclase de `APIRoute` | Middleware, con menos control sobre las excepciones |
| PL-6 | `TEST_DATABASE_URL` leída solo por las pruebas | Incluirla en `app/config.py` |

### Riesgos

| Riesgo | Mitigación |
|---|---|
| La base de desarrollo comparte el servidor propio con n8n y otros servicios | Límites de recursos, proyecto propio, inventario antes y después |
| Un cambio de SSH puede dejar sin acceso | `sshd -t`, sesión de administración abierta, cambio limitado a un usuario |
| Las pruebas locales dependen del túnel y de la red; serán más lentas | Error acotado y claro (D-4); la CI no depende del servidor propio |
| Interrupción brusca deja bases huérfanas | Nombre con fecha y eliminación manual documentada (D-5) |
| `appweb_test` puede crear muchas bases o llenar el disco compartido | Credencial solo en la PC y revisión de huérfanas |
| La inspección del servidor propio puede estar desactualizada | Comprobaciones previas obligatorias |
| Las versiones solo se han resuelto, no probado | El paso 1 instala y ejecuta la suite antes de continuar |
