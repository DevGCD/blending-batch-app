# Especificación «Acceso a datos y migraciones» (trabajo F0-03)

## Estado

**Aprobada e implementada.** Se omite el historial de aprobaciones de esta edición pública.

- Trabajo del backlog: **F0-03** (`docs/Roadmap.md`), estado en el backlog: `PENDIENTE`.
- Depende de F0-01 (`COMPLETADA`).

## Objetivo

Que la aplicación pueda conectarse a PostgreSQL, gestionar su esquema con migraciones, manejar transacciones por petición y probarse contra bases temporales, con una base de desarrollo en el servidor propio y una convención de fechas que cumpla NFR-08.

## Referencias a requisitos del maestro

| Identificador | Cómo se relaciona con este trabajo |
|---|---|
| NFR-08 (parcial) | Marcas de tiempo guardadas en UTC y mostradas en America/Chicago con horario de verano. La inmutabilidad de registros cerrados no es de este trabajo |
| NFR-06 (parcial) | «DB not exposed to the internet», aplicado aquí a la base de desarrollo del servidor propio. Producción es de F0-14 |
| NFR-04 (parcial) | «No secrets in the repository» |
| NFR-11 (parcial) | La CI ejecuta las pruebas, ahora también las que necesitan PostgreSQL |
| NFR-13 | Sin licencias de pago; usa el servidor propio existente |

Decisiones y diseño aplicables (no son requisitos del maestro): diseño §5, §5.1, §7.1, §10 y §11; DP-03 parte de desarrollo (decisión aprobada el 2026-12-02, instalación pendiente); DP-05 (SQLAlchemy 2.1, Alembic, psycopg 3 binario); DP-17 (GitHub Actions).

Casos del plan de pruebas: P0-008 a P0-012 y P0-112 a P0-128 (ver la columna «Caso» de los criterios).

## Alcance y exclusiones

### Estado actual (comprobado en el repositorio)

| Elemento | Hoy |
|---|---|
| Configuración (`app/config.py`) | Lee `APP_ENV`, `APP_NAME` y `SECRET_KEY`; no hay variables de base de datos |
| Acceso a datos, `migrations/`, `app/shared/` | No existen |
| `requirements.txt` | Sin SQLAlchemy, Alembic ni psycopg |
| CI (`.github/workflows/ci.yml`) | Python 3.14 en `ubuntu-24.04`; sin servicio PostgreSQL; sin secretos |
| Archivos Compose | No existen |

La infraestructura del servidor propio no se asume verificada (diseño §2.3).

### Incluido
1. Configuración externa de la conexión y acceso mediante SQLAlchemy y psycopg.
2. Sesión y transacción por petición.
3. Alembic con una migración base, aplicable y reversible.
4. Creación, aislamiento y eliminación de bases temporales de pruebas.
5. Convención de fechas (`timestamptz`), utilidad de reloj y conversión a America/Chicago.
6. PostgreSQL de desarrollo en un proyecto Compose propio del servidor propio, usado por túnel SSH.
7. PostgreSQL temporal propio en la CI.
8. Instrucciones de preparación, conexión y pruebas.

### Excluido
Tablas de negocio; usuarios, auditoría y sus permisos de base de datos (F0-04, F0-05); despliegue de la aplicación y de la base de producción, proxy, dominio y HTTPS (F0-14); respaldos (F0-15); correo y almacenamiento; interfaz gráfica; instalar PostgreSQL o Docker en la PC; cambios en n8n u otros servicios del servidor propio.

## Actores y permisos

| Actor | Puede | No puede |
|---|---|---|
| Quien desarrolla (usuario) | Preparar el entorno en el servidor propio, abrir el túnel, aplicar y revertir migraciones, ejecutar pruebas | — |
| Credencial de **desarrollo** | Usar la base de desarrollo, incluidas sus migraciones | Usar las bases de pruebas |
| Credencial de **pruebas** | Crear bases temporales, usarlas y eliminarlas | Conectarse a la base de desarrollo, ni eliminarla, ni eliminar bases de otros propietarios |
| Usuario SSH cotidiano | Abrir el túnel, con permisos limitados | Sus permisos exactos se definen en la planificación (D-7) |
| GitHub Actions | Crear y usar su PostgreSQL temporal | Acceder al servidor propio o usar credenciales reales |

Este trabajo no define permisos de usuarios de la aplicación. Toda acción sobre el servidor propio requiere autorización expresa del usuario en el paso correspondiente.

## Comportamiento esperado

### 1. Configuración y conexión
- La conexión se define fuera del código, mediante variables de entorno (el diseño §10.1 propone `DATABASE_URL`), con las mismas reglas de perfil y de `.env` de F0-01.
- La conexión de desarrollo y la de pruebas se configuran por separado. Las pruebas nunca toman como respaldo la conexión de desarrollo (P-1).
- La configuración de base de datos es obligatoria para arrancar con el perfil `production` y opcional en `development` y `test` mientras nada la use (D-3).
- `.env.example` documenta las variables sin valores secretos.
- Ni los mensajes de error, ni los registros, ni la representación de la configuración muestran la contraseña o la cadena de conexión completa.
- `GET /health` conserva su comportamiento y no consulta la base.

### 2. Sesión y transacción por petición
- Cada petición que usa la base recibe su propia sesión; dos peticiones no la comparten.
- La sesión de la petición se cierra y su conexión se devuelve siempre, haya éxito o error, incluido un fallo del commit. Una conexión libre que permanece en el pool es válida.
- El pool se libera al finalizar la aplicación; en las pruebas, al finalizar la fixture y antes de eliminar la base temporal.
- El commit es automático: si la petición termina bien, se confirma **antes de enviar la respuesta** (D-1).
- Una excepción o una respuesta de error (4xx o 5xx) revierte todos los cambios pendientes de la petición (D-1).
- Lo que deba persistir aunque la petición falle (FR-AUTH-01 AC4) se trata en F0-08.
- Se verifica con un recorrido de prueba que solo existe en las pruebas; no se añade ningún endpoint a la aplicación.

### 3. Migraciones
- `alembic upgrade head` sobre una base vacía termina sin errores, y la reversión hasta la versión inicial también.
- La migración base **no cambia el esquema** (P-5): no crea tablas de negocio y solo establece el punto de partida de la cadena.
- Qué se verifica: tras aplicar, la tabla de control de Alembic registra la revisión base; tras revertir, no registra ninguna; en ambos casos no hay tablas de negocio; y se puede volver a aplicar.
- Las migraciones usan la configuración externa; ningún archivo versionado contiene credenciales.

### 4. Bases temporales de pruebas
- Cada ejecución crea una base propia, con nombre único e identificable como de pruebas, y le aplica las migraciones.
- Desde que se confirma su creación, la base se elimina siempre al terminar: con pruebas correctas o fallidas, y también si falla la migración o cualquier otro paso de preparación. En esos fallos se informa el error original.
- El código de limpieza solo elimina la base que su propia ejecución creó. Nunca la de desarrollo, la de producción ni una ajena.
- Además, los permisos impiden a la credencial de pruebas eliminar bases de otros propietarios (P-2). Esos permisos no distinguen entre dos ejecuciones con la misma credencial: esa separación la garantiza el código de limpieza.
- Dos ejecuciones simultáneas no comparten base.
- Una interrupción brusca puede dejar una base huérfana (D-5).
- Con el perfil `production` las pruebas no crean ni eliminan bases (P-3).

### 5. Fechas
- Los instantes se manejan como fechas con zona horaria y se guardan en columnas `timestamptz`.
- Una fecha sin zona horaria se rechaza antes de guardarse (P-4).
- La base de zonas horarias se obtiene también en Windows con el paquete `tzdata`, dependencia aprobada para este trabajo (D-6).
- La conversión a America/Chicago aplica automáticamente el horario de verano y no altera el instante.
- El resultado no depende de la zona horaria del equipo, del servidor ni de la sesión de base de datos.
- Existe una utilidad de reloj en `shared` que entrega la hora actual en UTC y se puede fijar en las pruebas.
- Al no haber tablas de negocio, la persistencia se prueba con una tabla creada solo por las pruebas.

### 6. PostgreSQL de desarrollo en el servidor propio
- Proyecto Compose independiente, con red y volumen propios.
- Publicado únicamente en la interfaz loopback del servidor propio; la aplicación local se conecta por túnel SSH.
- Bases y credenciales de desarrollo y de pruebas separadas.
- Los datos de desarrollo se conservan al reiniciar o recrear el contenedor.
- Los proyectos y servicios que ya existían siguen funcionando.
- Solo contiene datos ficticios. No es la base de producción.

### 7. CI
- La CI levanta su propio PostgreSQL temporal y ejecuta las pruebas, incluidas las de integración.
- No usa el servidor propio, SSH, secretos del repositorio ni credenciales reales. Las credenciales del PostgreSQL temporal son desechables y pueden figurar en la definición del flujo.
- Si el servicio no está disponible, la ejecución termina como fallida.

### 8. Instrucciones
`README.md` explica, en orden y sin secretos: preparar la base en el servidor propio, crear las credenciales, abrir el túnel, configurar `.env`, aplicar y revertir migraciones, ejecutar las pruebas, detener el entorno y eliminar bases huérfanas.

## Reglas, validaciones y errores

| Situación | Resultado |
|---|---|
| Falta la configuración de base de datos al intentar usarla | Error claro que nombra la variable, sin valores |
| Falta al arrancar la aplicación | Con `production` no arranca y el error nombra la variable; con `development` y `test` arranca (D-3) |
| URL mal formada, contraseña incorrecta, túnel cerrado o servidor caído | Error en un tiempo acotado, sin credenciales; no se usa otra base como respaldo |
| Excepción o respuesta 4xx o 5xx | Se revierte y se cierra la sesión (D-1) |
| Falla el commit | La petición no se informa como exitosa |
| Falla una migración | El comando termina con error; no se informa como aplicada |
| Falla la creación de la base temporal | Las pruebas de integración terminan con error, no se omiten ni se informan como aprobadas (D-4) |
| Falla la migración o la preparación después de crear la base | Se informa el error y se elimina la base creada por esa ejecución, sin tocar otra |
| Falla la eliminación de la base temporal | Se informa con el nombre de la base; no se intenta eliminar ninguna otra |
| Perfil `production` al preparar las pruebas | No se crea ni se elimina ninguna base (P-3) |
| Falta la conexión de pruebas aunque exista la de desarrollo | Error; no se usa la de desarrollo (P-1) |
| El objetivo de limpieza no es la base creada por la ejecución | Se rechaza sin eliminar nada |
| Sin base disponible al ejecutar el comando único en local | Las pruebas de integración fallan (D-4) |
| Fecha sin zona horaria | Se rechaza (P-4) |

## Criterios de aceptación

Evidencia: **Local** = equipo de desarrollo (las pruebas con base usan el túnel al servidor propio); **servidor propio** = comprobación en el servidor o desde fuera de él; **Actions** = ejecución real en GitHub. Una evidencia no sustituye a otra.

| N.º | Criterio | Evidencia | Caso |
|---|---|---|---|
| 1 | Con una configuración válida, la aplicación ejecuta una consulta en PostgreSQL mediante SQLAlchemy y psycopg; cambiar de base solo requiere cambiar la configuración | Local, Actions | P0-112 |
| 2 | Con URL mal formada, contraseña incorrecta y servidor inaccesible se obtiene un error en un tiempo acotado, y ni el mensaje, ni la traza capturada, ni los registros, ni la representación de la configuración contienen la contraseña | Local, Actions | P0-113 |
| 3 | Ningún archivo versionado contiene credenciales reales y `.env.example` solo trae marcadores o valores vacíos | Local (revisión) | P0-114 |
| 4 | Dos peticiones usan sesiones distintas. Al terminar cada recorrido (éxito, excepción, respuesta 4xx o 5xx y fallo del commit) no quedan sesiones de petición activas, transacciones abiertas ni conexiones retenidas; las conexiones libres del pool son válidas. Al finalizar la aplicación o la fixture, el pool no conserva conexiones | Local, Actions | P0-115 |
| 5 | Una petición con éxito deja sus cambios visibles desde otra conexión antes de que el cliente reciba la respuesta; una que, tras escribir, lanza una excepción o responde 4xx o 5xx no deja ninguno; si falla el commit, la respuesta no es de éxito | Local, Actions | P0-116 |
| 6 | Sobre una base vacía, aplicar, revertir hasta el inicio y volver a aplicar terminan sin errores, con el estado de versión descrito en «Migraciones» y sin tablas de negocio | Local, Actions | P0-008, P0-009 |
| 7 | Dos ejecuciones de la suite, consecutivas o simultáneas, usan bases distintas. Al terminar no quedan sus bases, tanto con pruebas correctas o fallidas como cuando falla la migración u otro paso de preparación después de crear la base; en ningún caso se elimina otra | Local, Actions | P0-010, P0-117 |
| 8 | La limpieza no elimina la base de desarrollo ni otra base ajena, aunque exista con un nombre parecido o la configuración apunte a ella. Sin conexión de pruebas no se usa la de desarrollo (P-1), y con el perfil `production` no se crea ni elimina ninguna base (P-3) | Local, Actions | P0-010, P0-118 |
| 9 | Con la credencial de pruebas no es posible conectarse a la base de desarrollo, eliminarla ni eliminar otra base de un propietario distinto | servidor propio | P0-119 |
| 10 | Un instante guardado en `timestamptz` se recupera como el mismo instante, aunque la sesión de base de datos use una zona distinta de UTC; una fecha sin zona se rechaza | Local, Actions | P0-011 |
| 11 | La conversión a America/Chicago da el resultado de los ejemplos antes y después de cada cambio de horario, en Windows y en Linux | Local, Actions | P0-012 |
| 12 | PostgreSQL de desarrollo pertenece a un proyecto Compose con red y volumen propios, y los datos sobreviven a la recreación del contenedor | servidor propio | P0-120 |
| 13 | El puerto de la base escucha solo en loopback del servidor propio; desde un equipo externo la conexión directa falla y por el túnel SSH funciona | servidor propio, Local | P0-121 |
| 14 | Los contenedores y servicios que estaban activos antes de la instalación siguen activos después, comparando un inventario previo y posterior | servidor propio | P0-122 |
| 15 | La CI ejecuta las pruebas de integración contra su PostgreSQL temporal, sin secretos, SSH ni referencias al servidor propio, y el registro muestra cuántas se ejecutaron y que ninguna se omitió por falta de base | Actions, Local (revisión del flujo) | P0-123 |
| 16 | Un cambio que rompe una prueba de integración hace fallar la CI | Actions | P0-124 |
| 17 | `GET /health` responde igual que antes, también sin base disponible, y las pruebas anteriores siguen pasando, con el ajuste de las de arranque en `production` que exige D-3 | Local, Actions | P0-125 |
| 18 | Siguiendo solo `README.md`, partiendo de un clon limpio, se prepara el entorno, se abre el túnel, se migra y se ejecutan las pruebas; incluye cómo eliminar a mano una base huérfana (D-5) | Local, servidor propio (manual) | P0-126 |
| 19 | Sin configuración de base de datos, la aplicación no arranca con `production` (el error nombra la variable) y sí arranca con `development` y `test` | Local, Actions | P0-127 |
| 20 | Sin base disponible, el comando único de pruebas termina con error y ninguna prueba de integración figura como aprobada u omitida | Local | P0-128 |

## Ejemplos relevantes

**Fechas (criterios 10 y 11).**

| Instante UTC | America/Chicago |
|---|---|
| 2026-11-01 06:30 | 2026-11-01 01:30 (UTC−5) |
| 2026-11-01 07:30 | 2026-11-01 01:30 (UTC−6): misma hora local, instante distinto |
| 2027-03-14 07:59 | 2027-03-14 01:59 (UTC−6) |
| 2027-03-14 08:00 | 2027-03-14 03:00 (UTC−5): las 02:00 no existen ese día |

**Normal (criterios 6 y 7).** Con el túnel abierto se ejecutan las pruebas: se crea una base temporal, se migra, se prueba y se elimina. La base de desarrollo no cambia.

**Error: túnel cerrado (criterio 2).** La conexión falla en un tiempo acotado y el mensaje no incluye la contraseña.

**Error: petición (criterio 5).** El recorrido de prueba escribe un registro y lanza una excepción: desde otra conexión el registro no existe.

**Límite: limpieza (criterio 8).** Existe una base ajena con prefijo de pruebas. La ejecución elimina la suya y deja la ajena.

**Aislamiento de la CI (criterio 15).** Con el servidor propio apagado, la CI sigue pudiendo pasar.

## Dudas y decisiones pendientes

### Resueltas por el usuario el 2026-12-02

| ID | Decisión |
|---|---|
| D-1 | Commit automático por petición, antes de enviar la respuesta; reversión ante excepciones y respuestas de error (4xx y 5xx) |
| D-2 | El plan de pruebas §1.2 separa «Local» (credenciales de desarrollo y pruebas del servidor propio, nunca de producción) de «CI» (sin credenciales reales). Aplicado |
| D-3 | Configuración de base de datos obligatoria en `production`; opcional en `development` y `test` hasta que algo la use |
| D-4 | Sin base disponible, las pruebas de integración fallan |
| D-5 | Las bases huérfanas se eliminan a mano, con procedimiento documentado; sin borrado automático por patrón de nombre |
| D-6 | Se aprueba la dependencia `tzdata` |
| P-1 | Las pruebas nunca usan la conexión de desarrollo como respaldo |
| P-2 | La credencial de pruebas no puede eliminar bases que no sean suyas; la separación entre ejecuciones la garantiza el código de limpieza |
| P-3 | Con el perfil `production` las pruebas no crean ni eliminan bases |
| P-4 | Las fechas sin zona horaria se rechazan |
| P-5 | La migración base no cambia el esquema |

### Se resuelven en la planificación (ya registradas en el diseño §5.1)

| ID | Tema |
|---|---|
| D-7 | Versión de PostgreSQL (el maestro mostraba 16 en su diagrama de despliegue hasta la v2.13; **propuesta:** la misma versión mayor en el servidor propio y en la CI), puertos del servidor propio y del túnel, límites de recursos y usuario SSH cotidiano con permisos limitados |
| D-8 | Mecanismo para crear las bases temporales y para aplicar las protecciones ya obligatorias de la credencial de pruebas; tiempo límite de conexión |

### Otras observaciones

| ID | Tema |
|---|---|
| D-9 | **Resuelta (2026-12-02):** casos P0-112 a P0-128 registrados en el plan de pruebas y P0-008 a P0-012 precisados |
| D-10 | La separación entre el rol que migra y el rol de la aplicación, necesaria para `audit_log` (diseño §7.4), queda para F0-05 |
