# Plan de pruebas — Fase 0 (Fundamentos)

| Campo | Valor |
|---|---|
| Estado del documento | Plan de pruebas de la Fase 0 |
| Alcance | Solo Fase 0 |
| Requisitos | `docs/Master_Document.md` v2.14 (se citan por identificador; no se copian) |
| Diseño | `docs/Diseno_Funcional_Tecnico.md` (§11 estrategia de pruebas; decisiones `DP-xx`) |
| Backlog | `docs/Roadmap.md` (trabajos `F0-xx`) |
| Proceso | `docs/Proceso_Desarrollo.md` |

Este documento define **cómo se comprueba** cada requisito de la Fase 0. Los resultados de
ejecución se registran fuera de este documento (sección 6).

---

## 1. Alcance y ambientes

### 1.1 Alcance
Los requisitos de la Fase 0 del maestro (§11): FR-AUTH-01/02/03, FR-AUD-01 (usuarios
y roles), FR-STOR-02 (AC1), NFR-04/05/07, más NFR-06, NFR-08 (parcial), NFR-11 y NFR-14
según el diseño. Quedan fuera los requisitos de las fases 1 a 4 y lo señalado en la
sección 3.2.

### 1.2 Ambientes

| Ambiente | Uso en las pruebas | Datos | Reglas |
|---|---|---|---|
| **Local** | Pruebas automáticas (unitarias, integración, seguridad, contrato) | Ficticios; base PostgreSQL temporal creada y destruida por la ejecución, en la instancia de desarrollo del servidor propio por túnel SSH (F0-03) | Correo falso o de consola; almacenamiento local. Credenciales de desarrollo y pruebas del servidor propio, nunca de producción |
| **CI** | Pruebas automáticas (unitarias, integración, seguridad, contrato) | Ficticios; PostgreSQL temporal propio de la CI, sin acceso al servidor propio | Correo falso o de consola; almacenamiento local. Sin credenciales reales |
| **Integración externa** | Graph/OneDrive y n8n/EWS reales | Ficticios | Carpeta de pruebas de OneDrive (nunca `Productos/`) y buzón de prueba controlado. Requiere DP-02 y DP-03 |
| **Despliegue (servidor propio)** | Comprobaciones no destructivas del entorno desplegado | Ficticios | Solo lectura y verificación. Ninguna prueba destructiva, de carga ni de restauración sobre datos reales |
| **Restauración** | Ensayo de restauración | Copia de datos ficticios | En una base y un entorno **distintos** de producción |

Regla general: **ninguna prueba destructiva se ejecuta en producción** y ningún ambiente
distinto de producción usa credenciales de producción (diseño §5).

### 1.3 Tipos de caso
- **Automática (A):** pytest (o pruebas del frontend, según DP-18); se ejecuta localmente y en CI.
- **Manual (M):** la ejecuta una persona siguiendo los pasos; requiere evidencia.
- **Documental (D):** revisión de contenido de un documento o configuración.

### 1.4 Evidencia estándar
- **EV-A:** salida de pytest con identificador de cada prueba y resultado, versión de Python y commit.
- **EV-M:** pasos ejecutados, resultado observado, hora y captura o registro con datos ficticios.
- **EV-D:** referencia a la sección o archivo revisado y conclusión.
- **EV-I:** comandos y salida de infraestructura, con direcciones y nombres sensibles redactados.

**Ninguna evidencia incluye secretos, tokens, PIN, cookies de sesión ni enlaces de inicio de
sesión completos.** Si una captura los contiene, se redacta antes de adjuntarla.

---

## 2. Reglas de interpretación de resultados

- Una prueba que el entorno actual no puede ejecutar por falta de un tercero (autorización
  de IT, servidor propio, n8n) queda **BLOQUEADA**, no es un defecto.
- Es **FALLIDA** solo si el ambiente estaba disponible y el comportamiento observado no
  coincide con el esperado.
- **NO_EJECUTADA** es el estado inicial. Una prueba no ejecutada nunca cuenta como aprobada.
- Una respuesta del webhook de n8n **no demuestra** que el correo llegó: solo la recepción en
  el buzón lo demuestra (P0-076).
- Crear un respaldo **no demuestra** que pueda restaurarse: solo una restauración verificada
  lo demuestra (P0-098, P0-102).
- Las pruebas verifican comportamiento, no que existan archivos o clases.
- Los casos con umbrales o reglas pendientes de una decisión (DP-xx) se ejecutan cuando la
  decisión esté registrada; entre tanto no se marcan como aprobados.

---

## 3. Trazabilidad

### 3.1 Requisito → trabajo del backlog → casos

| Requisito | Trabajo(s) | Casos |
|---|---|---|
| FR-AUTH-01 AC1 | F0-08 | P0-019, P0-020, P0-030 |
| FR-AUTH-01 AC2 | F0-08 | P0-022, P0-023 |
| FR-AUTH-01 AC3 | F0-08 | P0-024 |
| FR-AUTH-01 AC4 | F0-08 | P0-025, P0-026, P0-027, P0-066 |
| FR-AUTH-01 AC5 | F0-08 | P0-032, P0-033, P0-034 |
| FR-AUTH-01 AC6 | F0-09 | P0-044, P0-045, P0-046 |
| FR-AUTH-01 AC7 | F0-09 | P0-041, P0-042, P0-043, P0-047, P0-048 |
| FR-AUTH-01 (envío del enlace) | F0-06, F0-18 | P0-071 a P0-078, P0-105 |
| FR-AUTH-02 AC1 | F0-04, F0-10, F0-12 | P0-052, P0-053, P0-054, P0-055 |
| FR-AUTH-03 (administración) | F0-04, F0-05, F0-10 | P0-013 a P0-018 |
| FR-AUTH-03 y FR-AUTH-02 (reglas de F0-04: duplicados, formato, roles, desactivados, último ADMIN, repetidas, restricciones y migración) | F0-04 | P0-129 a P0-143, P0-147, P0-148, P0-152 a P0-155 |
| FR-AUTH-03 AC2 y FR-AUD-01 (puerto de auditoría de F0-04, sin auditoría real) | F0-04 | P0-144 a P0-146 |
| NFR-11 (pruebas de F0-04 sin base y en la CI) y alcance sin HTTP | F0-04 | P0-149 a P0-151 |
| FR-AUTH-03 AC1 | F0-08, F0-10 | P0-020, P0-028, P0-029, P0-035 |
| FR-AUTH-03 AC2 | F0-05, F0-10 | P0-057, P0-058, P0-059, P0-060 |
| FR-AUD-01 AC1 | F0-05 | P0-061, P0-062 |
| FR-AUD-01 AC2 | F0-11 | P0-063, P0-064, P0-065 |
| FR-AUD-01 AC3 | F0-05, F0-13 | P0-067, P0-069 |
| FR-STOR-02 AC1 | F0-07, F0-16 | P0-079 a P0-088 |
| NFR-04 | F0-01, F0-13, F0-14 | P0-003, P0-108, P0-110, P0-090, P0-091, P0-093 |
| NFR-05 | F0-08, F0-09, F0-14 | P0-021, P0-031, P0-037 a P0-041, P0-106 |
| NFR-06 (parte de la fase) | F0-08, F0-09, F0-13, F0-14 | P0-025 a P0-027, P0-049 a P0-051, P0-068, P0-092, P0-119, P0-121 |
| NFR-07 (parte de base de datos; archivos en la Fase 2) | F0-15, F0-17 | P0-095 a P0-103 |
| NFR-08 (parcial) | F0-03 | P0-011, P0-012 |
| NFR-11 | F0-01, F0-02 | P0-004 a P0-007 |
| NFR-14 | F0-13 | P0-030, P0-069, P0-070 |
| R-12 y criterio «app Entra autorizada» | F0-16 | P0-089, P0-088 |
| Criterio «correo de prueba recibido» | F0-18 | P0-076 |
| Criterio «archivo de prueba en OneDrive» | F0-16 | P0-088 |
| Criterios de salida (conjunto) | F0-19 | P0-104 |
| Base técnica (configuración, migraciones, UTC) | F0-01, F0-03 | P0-001, P0-002, P0-107 a P0-111, P0-008 a P0-010, P0-112 a P0-128 |

### 3.2 Requisitos sin cobertura en la Fase 0

| Requisito | Motivo | Acción propuesta |
|---|---|---|
| FR-AUTH-02 AC2 (solo FORMULA_ADMIN crea fórmulas, especificaciones y categorías de pérdida) | No existen endpoints de fórmulas hasta la Fase 1 | Se cubre en la Fase 1 |
| FR-AUTH-02 AC1 (parte «crear, editar, firmar o cerrar un lote») | No existen acciones de lote en la Fase 0; la Fase 0 solo prueba que VIEWER recibe 403 en las acciones de administración | Se completa en las fases 1 y 2 |
| NFR-06: límite de 20 MB y tipos de archivo en cargas, actualización mensual de dependencias | No hay cargas de archivos en la Fase 0; la actualización mensual es un proceso, no una prueba de la fase | Cargas: Fase 2. Dependencias: ver O-3 |
| NFR-07: instantáneas incrementales de los archivos de lote (restic), pruebas trimestrales de restauración completa con archivos | Desde el maestro v2.12 son criterio de la Fase 2 (no existen archivos de lote en la Fase 0) | Se cubren en el plan de la Fase 2. El criterio de la Fase 0 es la parte de base de datos y la copia cifrada |
| FR-STOR-02 AC2 (script de migración a SharePoint) | Fuera de la Fase 0 desde el maestro v2.11 | Fase 4 |

---

## 4. Casos de prueba

Convenciones: los casos se identifican `P0-nnn` y no se reutilizan. Tipo: A, M o D
(sección 1.3). «Dep. externa»: `—` si no depende de terceros. Los datos son siempre
ficticios. Los casos de una misma fila de tabla comparten la evidencia indicada en su celda.

### 4.1 Configuración, arranque y CI (F0-01, F0-02)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-001 | La aplicación arranca con configuración completa. Base de F0-01 (spec F0-01 AC1, AC2, AC19, AC21) | A | Variables válidas del perfil de prueba; casos con `APP_NAME` ausente, en blanco y definida | Iniciar la aplicación y llamar a `GET /health` | Respuesta 200 con `status: ok` y `application` igual a `App_Web Blending` por defecto o al valor de `APP_NAME` si está definida; la configuración queda en `app.state.settings` | EV-A | — |
| P0-002 | Arranque rechazado con configuración incompleta o inválida (diseño §10.2; spec F0-01 AC3 a AC6, AC18) | A | Casos: `production` sin `SECRET_KEY`, con valor vacío y con solo espacios; `APP_ENV` con valor desconocido; `development` y `test` sin `SECRET_KEY`; un valor secreto no vacío y distinguible (por ejemplo, un texto único) presente en el entorno | Importar `app.main` y, en un subproceso, iniciar con Uvicorn, en cada caso | En los casos inválidos no se crea la aplicación: la importación falla con un error que nombra la variable (o lista los perfiles válidos) y el proceso termina con código distinto de cero; el valor secreto distinguible no aparece en el error ni en la salida, y los valores vacíos o con espacios se tratan como faltantes con el mensaje correspondiente (sin buscarlos en la salida). En `development` y `test` arranca y `SECRET_KEY` queda sin definir | EV-A | — |
| P0-003 | No hay secretos en el repositorio. NFR-04 | D | Árbol de trabajo y `.gitignore` | Revisar `.env.example` (solo marcadores) y comprobar que `.env`, `data/` y `backups/` están ignorados | Ninguna credencial real versionada | EV-D | — |
| P0-004 | Un único comando ejecuta las pruebas. NFR-11 | M | Entorno virtual con dependencias | Ejecutar el comando documentado en el README | Las pruebas corren y el resultado es legible | EV-M | — |
| P0-005 | La CI falla ante una prueba rota. NFR-11 | M | Rama de prueba con una prueba que falla a propósito (no se integra) | Abrir un Pull Request hacia `main` desde la rama (GitHub Actions, DP-17) y observar la CI | La ejecución termina en fallo, visible en el Pull Request, y el registro identifica la prueba | EV-M | — |
| P0-006 | La CI pasa con un cambio correcto. NFR-11 | M | Rama con cambio válido | Abrir un Pull Request hacia `main` desde la rama (GitHub Actions, DP-17) y observar la CI | La ejecución termina correctamente | EV-M | — |
| P0-007 | La CI no usa credenciales de producción. NFR-04, NFR-11 | D | Definición del flujo de CI | Revisar variables y secretos usados | Ninguna credencial de producción | EV-D | — |
| P0-107 | Origen de los valores de configuración (spec F0-01 AC7, AC16, AC17, AC19, AC20, AC21) | A | Entorno controlado; un `.env` temporal con valores conocidos, incluidas líneas sin valor; el `.env` real del equipo no se usa | Crear la configuración con: variable real y `.env` en conflicto; perfil `production` con `.env` presente; perfil `development` y `test` con `.env` ausente; `APP_ENV` solo en `.env`; `APP_ENV` con `Production` y ` production `; líneas sin valor en `.env`; `.env` en el directorio de trabajo; `.env` con `${VARIABLE}` definida con valores distintos en el entorno global y en el entorno recibido | La variable real prevalece; `${VARIABLE}` se lee literalmente, sin tomar valores de ningún entorno; en `production` no se lee `.env`; en `development` y `test` se lee y su ausencia no falla; un `APP_ENV` solo en `.env` no cambia el perfil; las mayúsculas y espacios del perfil se aceptan; las líneas sin valor se ignoran sin error; el `.env` se resuelve desde el directorio de trabajo | EV-A | — |
| P0-108 | `.env.example` es consistente con la configuración y no contiene credenciales (spec F0-01 AC8, AC21) | A | `config.py` y `.env.example` | Comparar las variables que lee `config.py` con las de `.env.example` y revisar que sus valores sean marcadores | Toda variable leída está en el ejemplo (`APP_ENV` como línea comentada con nota), los secretos con valor vacío y sin credenciales reales | EV-A | — |
| P0-109 | Las dependencias de pruebas están incorporadas e instalan (spec F0-01 AC10, AC11) | M | Entorno virtual limpio con Python 3.14 | Revisar `requirements.txt` (`pytest`, `pytest-cov`, `httpx` con versión fija, sin otras dependencias directas fuera de DP-05) y ejecutar `pip install -r requirements.txt` | La instalación termina sin errores | EV-M | — |
| P0-110 | `.env` local creado, ignorado y utilizable (spec F0-01 AC14) | M | `.env.example` | Crear `.env` desde el ejemplo, comprobar con `git status` y `git ls-files` que no se versiona, y arrancar la aplicación usándolo | La aplicación arranca; `.env` no aparece en Git; no se muestran valores en la evidencia | EV-M | — |
| P0-111 | Revisión de la entrega de F0-01: nombre unificado y sin capas vacías (spec F0-01 AC13, AC15) | D | Árbol de archivos y búsqueda del nombre anterior | Revisar que no existen `app/modules/` ni `app/shared/` vacías y buscar el nombre anterior de la aplicación | No hay carpetas vacías; el nombre anterior solo aparece en la nota del historial de revisiones del maestro | EV-D | — |

### 4.2 PostgreSQL y migraciones (F0-03)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-008 | Las migraciones se aplican sobre una base vacía (spec F0-03 criterio 6) | A | Base temporal vacía | Ejecutar la migración hasta la última versión | Sin errores; la tabla de control de Alembic registra la revisión base y no hay tablas de negocio | EV-A | — |
| P0-009 | Las migraciones se pueden revertir y volver a aplicar (spec F0-03 criterio 6) | A | Base migrada | Revertir hasta la versión inicial y aplicar de nuevo | Sin errores; tras revertir no hay revisión registrada ni tablas de negocio; al volver a aplicar queda la revisión base | EV-A | — |
| P0-010 | Las pruebas de integración están aisladas (spec F0-03 criterios 7 y 8) | A | Ejecuciones consecutivas y simultáneas; una base ajena con nombre parecido | Ejecutar la suite, con pruebas correctas y fallidas, y revisar las bases existentes | Cada ejecución usa una base distinta; al terminar no quedan las suyas y la ajena sigue existiendo | EV-A | — |
| P0-011 | Las marcas de tiempo se guardan en UTC. NFR-08 (spec F0-03 criterio 10) | A | Reloj fijo; tabla creada solo por las pruebas; sesión de base con una zona distinta de UTC | Guardar un instante y leerlo; intentar guardar una fecha sin zona | El valor es un `timestamptz` equivalente al instante; la fecha sin zona se rechaza | EV-A | — |
| P0-012 | La presentación usa America/Chicago, incluido el cambio de horario. NFR-08 (spec F0-03 criterio 11) | A | Instantes UTC alrededor de 2026-11-01 (fin del horario de verano) y 2027-03-14 (inicio); Windows y Linux | Formatear cada instante para presentación | Muestra la hora de Chicago correcta, con el desfase correspondiente antes y después del cambio, en ambos sistemas | EV-A | — |
| P0-112 | Conexión con configuración externa (criterio 1) | A | Base temporal | Ejecutar una consulta; repetir apuntando a otra base solo por configuración | Ambas consultas responden desde la base configurada, sin cambiar código | EV-A | — |
| P0-113 | Errores de conexión sin credenciales. NFR-04 (criterio 2) | A | Contraseña ficticia reconocible; URL mal formada, contraseña incorrecta y servidor inaccesible | Provocar cada fallo y revisar mensaje, traza, registros y representación de la configuración | Error en un tiempo acotado; la contraseña no aparece | EV-A | — |
| P0-114 | Sin credenciales versionadas. NFR-04 (criterio 3) | D | Archivos versionados y `.env.example` | Revisar los archivos de la entrega | Solo marcadores o valores vacíos; ninguna credencial real | EV-D | — |
| P0-115 | Sesión por petición y liberación de recursos (criterio 4) | A | Recorrido de prueba; base temporal | Recorrer éxito, excepción, respuesta 4xx, respuesta 5xx y fallo del commit; después cerrar la aplicación o fixture | Sesiones distintas; tras cada recorrido no hay sesiones activas, transacciones abiertas ni conexiones retenidas (las libres del pool son válidas); al cerrar, el pool no conserva conexiones | EV-A | — |
| P0-116 | Límites de la transacción (criterio 5) | A | Recorrido de prueba que escribe | Responder con éxito, con excepción, con 4xx, con 5xx y forzando el fallo del commit; consultar desde otra conexión | Con éxito los cambios son visibles antes de recibir la respuesta; en los demás casos no queda ninguno; el fallo del commit no devuelve éxito | EV-A | — |
| P0-117 | Limpieza ante fallos de preparación (criterio 7) | A | Base ajena presente; migración que falla y preparación que falla, ambas provocadas después de crear la base | Ejecutar cada caso y revisar las bases existentes | Se informa el error original; se elimina solo la base creada por esa ejecución | EV-A | — |
| P0-118 | La limpieza no alcanza bases ajenas (criterio 8) | A | Bases ficticias ajenas que hacen de desarrollo y de nombre parecido; nunca la base de desarrollo real | Apuntar la limpieza a una ajena; ejecutar sin conexión de pruebas; preparar las pruebas con el perfil `production` | Se rechaza sin eliminar; no se usa la conexión de desarrollo; con `production` no se crea ni elimina ninguna base | EV-A | — |
| P0-119 | Permisos de la credencial de pruebas. NFR-06 (criterio 9) | M | Instancia de desarrollo; una base ficticia de otro propietario creada para la prueba | Con la credencial de pruebas, intentar conectar a la base de desarrollo y eliminar la base ficticia; para la de desarrollo, comprobar propietario y privilegios sin ejecutar su eliminación | Conexión y eliminación rechazadas; la credencial no es propietaria de la base de desarrollo ni tiene privilegios para eliminarla | EV-I | DP-03 |
| P0-120 | Proyecto Compose propio y persistencia (criterio 12) | M | Instancia de desarrollo con un dato ficticio | Revisar proyecto, red y volumen; recrear el contenedor y consultar el dato | Proyecto, red y volumen propios; el dato permanece | EV-I | DP-03 |
| P0-121 | Base de desarrollo solo en loopback. NFR-06 (criterio 13) | M | servidor propio y equipo externo | Revisar en qué dirección escucha el puerto; conectar directamente desde fuera y por el túnel SSH | Escucha solo en loopback; la conexión directa falla y por el túnel funciona | EV-I | DP-03 |
| P0-122 | Servicios existentes del servidor propio intactos (criterio 14) | M | Inventario de contenedores y servicios anterior a la instalación | Repetir el inventario después y comparar | Todo lo que estaba activo sigue activo | EV-I | DP-03 |
| P0-123 | CI con PostgreSQL temporal propio. NFR-11 (criterio 15) | M | Flujo de CI y una ejecución real | Revisar el flujo y el registro de la ejecución | Sin secretos, SSH ni referencias al servidor propio; las pruebas de integración se ejecutan y ninguna se omite por falta de base | EV-M, EV-D | — |
| P0-124 | La CI falla ante una prueba de integración rota (criterio 16) | M | Rama de prueba que no se integra | Abrir un Pull Request con la prueba rota | La ejecución falla e identifica la prueba | EV-M | — |
| P0-125 | `/health` sin base y pruebas anteriores (criterio 17) | A | Sin base accesible para la petición a `/health` | Pedir `/health`; ejecutar la suite completa con base | `/health` responde igual que antes; las pruebas anteriores pasan con el ajuste de D-3 | EV-A | — |
| P0-126 | Instrucciones reproducibles (criterio 18) | M | Clon limpio y acceso autorizado al servidor propio | Seguir solo `README.md`, incluida la eliminación manual de una base huérfana ficticia | Se prepara el entorno, se conecta, se migra, se prueba y se elimina la huérfana | EV-M | DP-03 |
| P0-127 | Configuración de base según el perfil (criterio 19) | A | Sin configuración de base de datos | Arrancar con `production`, `development` y `test` | `production` no arranca y nombra la variable; los otros dos arrancan | EV-A | — |
| P0-128 | El comando de pruebas falla sin base (criterio 20) | M | Base inaccesible en local | Ejecutar el comando único de pruebas | Termina con error; ninguna prueba de integración figura como aprobada u omitida | EV-M | — |

### 4.3 Usuarios, roles y alta inicial (F0-04, F0-05)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-013 | Crear un usuario con uno o varios roles. FR-AUTH-02, FR-AUTH-03 | A | Base temporal | Crear usuarios con un rol y con dos roles | Se guardan con sus roles y `active` verdadero | EV-A | — |
| P0-014 | Correo normalizado y único. FR-AUTH-03 | A | Casos: `Ana@Empresa.com`, con espacios laterales, y un duplicado en otras mayúsculas | Crear el primero y luego el duplicado | Se guarda en minúsculas y sin espacios; el duplicado se rechaza | EV-A | — |
| P0-015 | Entradas inválidas rechazadas. FR-AUTH-03 | A | Casos: correo sin formato válido, rol fuera de los cinco | Intentar crear cada caso | Se rechazan y no se crea ningún registro | EV-A | — |
| P0-016 | Desactivar no borra. FR-AUTH-03, diseño §7.1 | A | Usuario activo | Desactivarlo | `active` falso y `deactivated_at` con valor; el registro sigue existiendo | EV-A | — |
| P0-017 | Alta inicial del primer ADMIN. FR-AUTH-03 | A | Configuración de alta inicial con un correo ficticio | Ejecutar el comando de alta | Existe un usuario ADMIN activo y su alta queda en la auditoría con autor «sistema» | EV-A | DP-08 |
| P0-018 | El alta inicial es única y exige configuración | A | Casos: comando repetido; correo no configurado | Ejecutarlo en cada caso | No se crea un segundo ADMIN inicial; sin configuración falla con mensaje claro y sin crear nada | EV-A | DP-08 |
| P0-129 | Correo de un usuario desactivado reservado. Spec F0-04 crit. 3; FR-AUTH-03 | A | Usuario `ana@empresa.com` desactivado | Crear un usuario nuevo con `ANA@empresa.com` | Se rechaza como correo duplicado; el desactivado no cambia y no se crea ningún registro | EV-A | D-7 (spec F0-04, confirmada el 2026-12-10) |
| P0-130 | Límites de longitud del correo y del nombre, en el valor y por encima, medidos tras normalizar. Spec F0-04 crit. 4, 6, 27 y 29; FR-AUTH-03 | A | Casos de correo: parte local de 64 y de 65; etiqueta de dominio de 63 y de 64; completo de 254 (construido con parte local de 64 y etiquetas de 63, 63 y 61) y de 255; el de 254 con espacios exteriores y mayúsculas. Casos de nombre: 200 y 201 puntos de código; 200 veces `ñ`; el de 200 con espacios exteriores | Intentar crear cada caso | Se aceptan 64, 63, 254 y 200 (también con espacios exteriores o mayúsculas, que no cuentan); se rechazan 65, 64, 255 y 201 y no se crea ningún registro | EV-A | D-6b, D-11 y D-12 (spec F0-04, confirmadas el 2026-12-10) |
| P0-131 | Rol fuera de los cinco en cada operación. Spec F0-04 crit. 5; FR-AUTH-02 | A | Usuario existente; casos `SUPERUSER`, `admin` en minúsculas y cadena vacía; alta con un rol válido y otro inválido | Intentar el alta, asignar y retirar con cada caso | Todas se rechazan; el alta mixta no crea el usuario ni con el rol válido; los roles del usuario existente no cambian | EV-A | D-6a (spec F0-04, confirmada el 2026-12-10) |
| P0-132 | Nombre obligatorio. Spec F0-04 crit. 6; diseño §7.2 | A | Casos: nombre vacío y solo con espacios | Intentar crear cada caso | Se rechazan y no se crea ningún registro | EV-A | — |
| P0-133 | Altas simultáneas con el mismo correo. Spec F0-04 crit. 7; FR-AUTH-03 | A | Base temporal; dos conexiones; mismo correo | Crear el usuario a la vez desde ambas conexiones | Queda un solo usuario y una de las dos altas se rechaza como duplicada | EV-A | — |
| P0-134 | No existe borrado de usuarios. Spec F0-04 crit. 9; diseño §7.1 | D | Código del módulo `auth` y sus pruebas | Revisar los casos de uso y el repositorio, y contar usuarios antes y después de cada operación en las pruebas | Ningún caso de uso ni método del repositorio elimina un usuario y el número de usuarios no disminuye en ninguna prueba | EV-D | — |
| P0-135 | Asignar un rol. Spec F0-04 crit. 10; FR-AUTH-02, FR-AUTH-03 | A | Usuario con `ADMIN` | Asignarle `FORMULA_ADMIN` | Tiene `ADMIN` y `FORMULA_ADMIN`; no perdió ninguno | EV-A | — |
| P0-136 | Retirar un rol. Spec F0-04 crit. 11; FR-AUTH-03 | A | Usuario con `ADMIN` y `SUPERVISOR` | Retirarle `SUPERVISOR` | Tiene solo `ADMIN`; con PostgreSQL, la asignación retirada ya no existe y el usuario sí; el puerto recibe el evento de rol retirado | EV-A | D-8 (spec F0-04, confirmada el 2026-12-10) |
| P0-137 | Usuario inexistente. Spec F0-04 crit. 12 | A | Identificador que no existe | Desactivar, asignar y retirar sobre él | Las tres se rechazan con el error de usuario inexistente; no cambia nada ni se invoca el puerto de auditoría | EV-A | — |
| P0-138 | Solo un ADMIN activo opera. Spec F0-04 crit. 13; FR-AUTH-03 | A | Autores: uno por cada rol que no es `ADMIN`, uno desactivado, uno inexistente y uno activo con `SUPERVISOR` y `ADMIN` | Cada autor intenta crear, desactivar, asignar y retirar | Solo el autor activo con `ADMIN` tiene éxito; los demás se rechazan sin cambios ni entrada de auditoría | EV-A | D-1 (spec F0-04, confirmada el 2026-12-10) |
| P0-139 | Siempre al menos un rol. Spec F0-04 crit. 14 | A | Usuario con un solo rol; lista de roles vacía | Retirar su único rol; crear un usuario sin roles | Ambas se rechazan; el usuario conserva su rol y no se crea ningún registro | EV-A | D-2 (spec F0-04, confirmada el 2026-12-10) |
| P0-140 | Usuario desactivado congelado. Spec F0-04 crit. 15 | A | Usuario desactivado | Asignarle un rol y retirarle uno | Ambas se rechazan; sus roles no cambian | EV-A | D-3 (spec F0-04, confirmada el 2026-12-10) |
| P0-141 | Protección del último ADMIN activo. Spec F0-04 crit. 16 | A | Un solo ADMIN activo; después dos | Con uno: desactivarlo y retirarle `ADMIN`. Con dos: desactivar a uno y retirarle `ADMIN` al otro en pruebas separadas | Con uno se rechazan ambas; con dos se permite y queda al menos un ADMIN activo | EV-A | D-4 (spec F0-04, confirmada el 2026-12-10) |
| P0-142 | Concurrencia sobre el último ADMIN. Spec F0-04 crit. 16 | A | Base temporal; dos ADMIN activos; dos conexiones | Ejecutar a la vez: dos desactivaciones cruzadas; dos retiradas de `ADMIN` cruzadas; una desactivación y una retirada de `ADMIN` sobre el otro | En ningún caso quedan cero ADMIN activos; las operaciones que lo habrían dejado se rechazan | EV-A | D-4 (spec F0-04, confirmada el 2026-12-10) |
| P0-143 | Operaciones repetidas. Spec F0-04 crit. 17 | A | Usuario desactivado; usuario con un rol | Desactivar al desactivado; asignar un rol ya asignado; retirar uno no asignado; alta o asignación con un rol repetido en la solicitud | Todas se rechazan con su error, sin cambios ni evento de cambio | EV-A | D-5 (spec F0-04, confirmada el 2026-12-10) |
| P0-144 | El puerto de auditoría recibe los datos de cada cambio. Spec F0-04 crit. 18; FR-AUTH-03 AC2, FR-AUD-01 | A | Auditoría de doble de prueba; reloj fijo | Crear, desactivar, asignar y retirar, con y sin motivo | Una sola invocación por operación (la desactivación sin motivo se aplica y lleva el motivo vacío) con autor, fecha y hora (UTC, del reloj), acción, entidad, identificador, valor anterior, valor nuevo y motivo; alta: vacío a datos; desactivar: activo verdadero a falso; roles: lista antes y después | EV-A | — |
| P0-145 | Lo rechazado no se audita. Spec F0-04 crit. 19; diseño §7.4 | A | Auditoría de doble de prueba | Provocar un rechazo de cada tipo de los casos P0-129 a P0-143 | Ningún rechazo entrega un evento de cambio al puerto ni cambia el estado; el puerto de F0-04 no define eventos de intentos rechazados (DP-07, fase posterior) | EV-A | — |
| P0-146 | Un fallo de auditoría revierte el cambio. Spec F0-04 crit. 20; diseño §7.4 | A | Base temporal; puerto de auditoría falso que falla | Ejecutar cada una de las cuatro operaciones | Cada operación falla y, desde otra conexión, no se ve ningún cambio | EV-A | — |
| P0-147 | La base impone las invariantes. Spec F0-04 crit. 21; DP-10, diseño §7.2 | A | Base temporal; inserciones directas sin pasar por los casos de uso | Insertar un correo duplicado, un rol fuera de los cinco, un rol repetido para el mismo usuario y un estado activo que contradiga la fecha de desactivación | Todas las inserciones son rechazadas por la base | EV-A | — |
| P0-148 | Migración de usuarios y roles aplicable y reversible. Spec F0-04 crit. 22 | A | Base temporal vacía | Aplicar hasta la cabeza, revertir hasta `0001_base`, volver a aplicar | Sin errores; al revertir desaparecen las tablas de F0-04 y queda el estado de `0001_base`. Las pruebas de P0-008 y P0-009 se ajustan a que la cabeza ya tiene tablas; su registro anterior, de F0-03, no se modifica | EV-A | — |
| P0-149 | Las pruebas unitarias no necesitan base. Spec F0-04 crit. 23 | A | Sin configuración de base de datos | Ejecutar `python -m pytest -m "not database"` | Las pruebas unitarias de F0-04 pasan sin base | EV-A | — |
| P0-150 | F0-04 no añade rutas HTTP. Spec F0-04 crit. 24 | D | Aplicación de F0-04 | Listar las rutas de la aplicación y comparar con las anteriores | Solo existen las rutas previas (`/health` y las de la documentación) | EV-D | — |
| P0-151 | La CI pasa con F0-04. Spec F0-04 crit. 25; NFR-11 | M | Pull Request de F0-04 hacia `main` | Abrir el Pull Request y revisar la ejecución en GitHub Actions | Suite completa, con las pruebas `database`, aprobada y sin omitidas | EV-M | — |
| P0-152 | Correos válidos aceptados y normalizados, sin comprobar buzón ni dominio. Spec F0-04 crit. 26; FR-AUTH-03 | A | Casos: `ana@empresa.com`, `  Ana.Lopez+Blending@Sub.Empresa.com `, `ana@otra-empresa.org`; red no disponible | Crear un usuario con cada caso | Se aceptan; se guardan `ana@empresa.com`, `ana.lopez+blending@sub.empresa.com` y `ana@otra-empresa.org`; no se hace ninguna consulta de red ni se restringe el dominio | EV-A | D-6a (spec F0-04, confirmada el 2026-12-10) |
| P0-153 | Formas de correo rechazadas por D-11. Spec F0-04 crit. 28; FR-AUTH-03 | A | Casos: `ana@localhost`, `"ana lopez"@empresa.com`, `ana@[192.168.0.1]`, `ana@192.168.0.1`, `análisis@empresa.com` y una letra no ASCII en el dominio | Intentar crear cada caso | Todos se rechazan y no se crea ningún registro | EV-A | D-11 (spec F0-04, confirmada el 2026-12-10) |
| P0-154 | El nombre admite Unicode y se mide en puntos de código. Spec F0-04 crit. 29; FR-AUTH-03 | A | Casos: `José Ñandú López`, `  José Ñandú López  `, 200 veces `ñ` (400 bytes en UTF-8) y 201 veces `ñ` | Intentar crear cada caso | Se aceptan los tres primeros, guardados sin espacios exteriores; el de 201 se rechaza y no crea ningún registro | EV-A | D-6b y D-12 (spec F0-04, confirmadas el 2026-12-10) |
| P0-155 | Carácter no ASCII rechazado antes de normalizar. Spec F0-04 crit. 30; FR-AUTH-03 | A | Casos: `\u00a0ana@empresa.com`, `ana@empresa.com\u00a0`, parte local con el signo Kelvin (U+212A) que en minúsculas daría `k`, y `  ana@empresa.com  ` con espacios ASCII | Intentar crear cada caso | Los tres primeros se rechazan y no se crea ningún registro; el último se acepta como `ana@empresa.com` | EV-A | D-13 (spec F0-04, confirmada el 2026-12-10) |

Los casos P0-129 a P0-155 pertenecen a F0-04 y se derivan de los criterios de `specs/F0-04_usuarios-roles/spec.md`.

### 4.4 Enlaces mágicos y sesión (F0-08)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-019 | Respuesta neutra idéntica. AC1 | A | Usuario activo, usuario inexistente, usuario inactivo | Solicitar enlace para cada uno | Mismo código y mismo cuerpo en los tres casos | EV-A | — |
| P0-020 | Solo un usuario activo recibe el enlace. AC1, FR-AUTH-03 AC1 | A | Mismos tres usuarios y correo falso | Solicitar enlace para cada uno | Se envía un único correo, al usuario activo; ninguno al inexistente ni al inactivo | EV-A | — |
| P0-021 | El token se guarda solo como hash. NFR-05 | A | Solicitud de enlace con correo falso | Leer el token enviado y la fila de la base | La base contiene el SHA-256 del token y nunca el token | EV-A | — |
| P0-022 | El enlace vence a los 15 minutos. AC2 | A | Reloj fijo; enlace emitido a las 10:00:00 | Confirmar a las 10:14:59 y en otro caso a las 10:15:01 | A los 14:59 inicia sesión; a las 15:01 muestra «enlace expirado» y ofrece uno nuevo | EV-A | — |
| P0-023 | Uso único y tokens inválidos. AC2 | A | Enlace válido; token inexistente; token con un carácter alterado | Confirmar dos veces el válido; confirmar los inválidos | El segundo uso y los inválidos muestran «enlace expirado» (mismo mensaje) | EV-A | — |
| P0-024 | El GET no consume el enlace. AC3 | A | Enlace válido | Hacer `GET` varias veces, luego `POST` | Los GET muestran el botón «Sign in» y no crean sesión; el POST crea la sesión | EV-A | — |
| P0-025 | Límite de 5 solicitudes por correo y hora. AC4 | A | Reloj fijo; usuario activo | Solicitar 6 enlaces en una hora | Las 5 primeras se procesan; la 6.ª se rechaza sin enviar correo y queda registrada | EV-A | DP-07 |
| P0-026 | La ventana se reinicia y el correo se normaliza. AC4 | A | Reloj fijo | Agotar el límite; avanzar una hora y un minuto; repetir con el correo en otras mayúsculas | Con otras mayúsculas el contador es el mismo; tras la hora se permite de nuevo | EV-A | — |
| P0-027 | Límite por IP. NFR-06 | A | Varios correos desde una misma IP | Superar el umbral por IP | Se rechaza al superar el umbral y queda registrado | EV-A | DP-19 |
| P0-028 | Usuario desactivado después de solicitar el enlace. AC1, FR-AUTH-03 | A | Enlace válido; desactivar al usuario | Confirmar el enlace | No se crea sesión; se muestra «enlace expirado» | EV-A | — |
| P0-029 | Desactivación simultánea con la confirmación. FR-AUTH-03 | A | Dos conexiones a la base | Desactivar mientras se confirma el enlace | Nunca queda una sesión activa para el usuario desactivado | EV-A | — |
| P0-030 | Fallo al enviar el correo. AC1, NFR-14 | A | Correo falso que devuelve cada error (rechazado, no disponible, resultado incierto) | Solicitar un enlace | El usuario ve el mismo mensaje neutro; el error queda registrado técnicamente | EV-A | — |
| P0-031 | Atributos de la cookie de sesión. NFR-05 | A | Sesión creada | Revisar la cabecera `Set-Cookie` | HttpOnly, Secure y SameSite=Lax | EV-A | — |
| P0-032 | Sesión de 12 horas. AC5 | A | Reloj fijo; sesión sin confianza | Usarla a las 11:59 h y a las 12:01 h | Válida a las 11:59 h; vencida a las 12:01 h (límite según DP-13) | EV-A | DP-13 |
| P0-033 | Sesión de 30 días en dispositivo de confianza. AC5 | A | Reloj fijo; sesión marcada de confianza | Usarla a los 29 días 23 h y a los 30 días 1 min | Válida antes del límite; vencida después | EV-A | DP-13 |
| P0-034 | El cierre de sesión la invalida. AC5 | A | Sesión activa | Cerrar sesión y reutilizar la cookie | La petición posterior devuelve 401 | EV-A | — |
| P0-035 | Las sesiones de un usuario desactivado se revocan en ≤ 1 min. FR-AUTH-03 AC1 | A | Sesión activa; reloj fijo | Desactivar al usuario y usar la sesión a los 59 s | La sesión deja de ser válida dentro del minuto | EV-A | — |
| P0-036 | Tokens y PIN no aparecen en los registros. NFR-04, NFR-14 | A | Captura de registros durante las pruebas de acceso | Ejecutar solicitud, confirmación y PIN con valores conocidos y buscarlos en los registros | Ninguno de los valores aparece | EV-A | — |

### 4.5 CSRF (F0-08)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-037 | Peticiones previas a la sesión sin protección válida. NFR-05 | A | Variantes: sin cabecera CSRF; valor distinto del de la cookie; firma alterada; `Origin` distinto de `APP_BASE_URL`; tipo de contenido no JSON | Enviar la solicitud de enlace y la confirmación en cada variante | Todas devuelven 403 y no tienen efecto | EV-A | — |
| P0-038 | Petición previa a la sesión correcta. NFR-05 | A | Cookie `__Host-csrf`, cabecera coincidente, `Origin` correcto, JSON | Enviar ambas peticiones | Se aceptan | EV-A | — |
| P0-039 | Fijación de sesión. NFR-05 | A | Sesión recién creada | Comparar el token previo y el nuevo y usar el previo | Se emite un token CSRF nuevo ligado a la sesión; el previo deja de valer | EV-A | — |
| P0-040 | CSRF por sesión. NFR-05 | A | Sesión autenticada y una segunda sesión | Petición que cambia estado sin token, con token correcto, con token de la otra sesión; un GET sin token | Sin token y con token ajeno: 403; con token correcto: se acepta; el GET no lo exige | EV-A | — |

### 4.6 PIN y bloqueo (F0-09)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-041 | El PIN se guarda con hash. AC7, NFR-05 | A | Usuario que crea PIN | Leer la fila de la base | `pin_hash` no es el PIN y verifica correctamente contra él | EV-A | — |
| P0-042 | Formato del PIN. AC6 | A | PIN de 4 y 6 dígitos; de 3 y 7 dígitos; con letras | Intentar crear cada uno | 4 y 6 dígitos se aceptan; los demás se rechazan | EV-A | — |
| P0-043 | Creación inicial del PIN. AC6 | A | Usuario cuyo rol exige PIN, primer inicio de sesión | Iniciar sesión por primera vez | Antes de continuar se exige crear el PIN (forma según DP-09) | EV-A | DP-09 |
| P0-044 | Bloqueo por inactividad en los cuatro roles. AC6 | A | Reloj fijo; ADMIN, SUPERVISOR, FORMULA_ADMIN, RELEASE_APPROVER | Probar a los 59 min y a los 61 min de inactividad; probar con actividad a los 50 min | A los 59 min no se bloquea; a los 61 min se bloquea; la actividad reinicia el contador | EV-A | — |
| P0-045 | VIEWER no usa PIN. AC6 | A | Usuario VIEWER | Dejar pasar más de 1 h de inactividad | La sesión no se bloquea ni solicita PIN | EV-A | — |
| P0-046 | Desbloqueo y respuesta distinguible. AC6 | A | Sesión bloqueada | Pedir un recurso; enviar el PIN correcto | Mientras está bloqueada la respuesta es distinta de 401; con el PIN correcto vuelve a estar activa | EV-A | — |
| P0-047 | Intentos fallidos. AC7 | A | Sesión bloqueada | Enviar PIN incorrecto 1 a 4 veces y una 5.ª | Intentos 1–4 informan los restantes; el 5.º cierra la sesión y exige enlace nuevo | EV-A | — |
| P0-048 | El PIN solo se restablece con enlace. AC7 | A | Usuario con sesión | Intentar cambiar el PIN sin enlace de inicio de sesión reciente; luego tras iniciar con enlace | Sin enlace se rechaza; con enlace se permite | EV-A | — |
| P0-049 | Límite de PIN por correo con sesiones nuevas. NFR-06 | A | Reloj fijo; varias sesiones del mismo correo | Superar el umbral repartiendo los intentos en sesiones distintas | Se devuelve 429 y no se evalúan más PIN | EV-A | DP-19 |
| P0-050 | Límite de PIN por IP. NFR-06 | A | Varios correos desde una IP | Superar el umbral | 429 | EV-A | DP-19 |
| P0-051 | Fin de la ventana y registro del bloqueo. NFR-06 | A | Reloj fijo | Avanzar el tiempo más allá de la ventana y revisar el registro | Se vuelve a evaluar el PIN; cada bloqueo quedó registrado | EV-A | DP-19, DP-07 |

### 4.7 Permisos y frontend (F0-10, F0-12)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-052 | Matriz de permisos por rol. FR-AUTH-02 AC1 | A | Un usuario por cada rol (ADMIN, SUPERVISOR, FORMULA_ADMIN, RELEASE_APPROVER, VIEWER) | Cada rol intenta: crear y desactivar usuarios, asignar roles, consultar y exportar la auditoría | Solo ADMIN tiene éxito; los demás reciben 403 | EV-A | — |
| P0-053 | Sin sesión. FR-AUTH-02 | A | Sin cookie | Llamar a cada endpoint protegido | 401 | EV-A | — |
| P0-054 | Roles combinados | A | Usuario con SUPERVISOR y ADMIN | Ejecutar las acciones de administración | Se permiten (obtiene ambos conjuntos) | EV-A | — |
| P0-055 | La UI oculta las acciones sin permiso y la API sigue protegiendo. FR-AUTH-02 AC1 | A | Pantallas con un usuario VIEWER y uno ADMIN | Renderizar las pantallas y forzar la llamada a la API | VIEWER no ve las acciones; la llamada directa devuelve 403 | EV-A | DP-18 |
| P0-056 | Recorrido de acceso en la interfaz. FR-AUTH-01 | M | Entorno de desarrollo con correo de consola | Solicitar enlace, abrirlo, pulsar «Sign in», bloquear por inactividad y desbloquear con PIN | Cada paso funciona y los mensajes coinciden con lo esperado; la cabecera CSRF se envía | EV-M | DP-18 |

### 4.8 Auditoría (F0-05, F0-11)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-057 | Crear un usuario se audita. FR-AUTH-03 AC2 | A | ADMIN | Crear un usuario | Entrada con usuario autor, fecha, acción, entidad y valor nuevo | EV-A | — |
| P0-058 | Desactivar se audita. FR-AUTH-03 AC2 | A | ADMIN | Desactivar un usuario | Entrada con `active` anterior y nuevo | EV-A | — |
| P0-059 | Cambio de roles se audita. FR-AUTH-03 AC2 | A | ADMIN | Asignar y retirar un rol | Entrada con la lista de roles antes y después | EV-A | — |
| P0-060 | Atomicidad cambio–auditoría. diseño §7.4 | A | Adaptador de auditoría que falla | Crear un usuario | El cambio se revierte; no queda un usuario sin su entrada | EV-A | — |
| P0-061 | La base impide editar o borrar la auditoría. FR-AUD-01 AC1 | A | Conexión con el rol de base de datos de la aplicación | Intentar `UPDATE` y `DELETE` sobre `audit_log` | Ambos son rechazados por la base de datos | EV-A | — |
| P0-062 | La API no permite editar ni borrar. FR-AUD-01 AC1 | A | ADMIN | Intentar modificar y borrar entradas por la API | No existe operación; la petición se rechaza | EV-A | — |
| P0-063 | Solo ADMIN consulta y exporta. FR-AUD-01 AC2 | A | Un usuario por rol | Consultar y exportar con cada uno | Solo ADMIN; los demás 403 | EV-A | — |
| P0-064 | Filtros y paginación. FR-AUD-01 AC2 | A | Registros de varias fechas, usuarios y acciones | Filtrar por fecha, usuario y acción; pedir la última página y una página vacía | Devuelve exactamente los registros esperados; la página vacía no falla | EV-A | — |
| P0-065 | Exportación a CSV. FR-AUD-01 AC2 | A | Registros con comas, comillas, saltos de línea y acentos | Exportar y leer el CSV | El CSV contiene los mismos registros sin pérdida ni corrupción | EV-A | — |
| P0-066 | Se registran los eventos de seguridad. AC4 de FR-AUTH-01 | A | Solicitud rechazada, PIN fallido, límite superado | Provocar cada evento | Cada evento queda registrado en el destino decidido en DP-07 | EV-A | DP-07 |
| P0-067 | La auditoría no depende del registro técnico. FR-AUD-01 AC3 | A | Registro técnico desactivado en la prueba | Crear un usuario | La entrada de auditoría existe en la base | EV-A | — |

### 4.9 Cabeceras y registros técnicos (F0-13)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-068 | Cabeceras de seguridad. NFR-06 | A | Aplicación en pruebas | Revisar las cabeceras de respuesta (CSP, HSTS y las definidas en la especificación) | Presentes con los valores esperados | EV-A | — |
| P0-069 | Errores registrados sin secretos. NFR-14, FR-AUD-01 AC3 | A | Error forzado con un valor secreto conocido en la petición | Provocar el error y revisar el registro | El error queda registrado; el secreto no aparece | EV-A | — |
| P0-070 | Los errores son visibles al SUPERVISOR en pantalla. NFR-14, DP-20 | M | Error de aplicación y correo fallido provocados | Entrar como SUPERVISOR y abrir la pantalla de errores | Ambos eventos son visibles | EV-M | DP-18 |

### 4.10 Correo (F0-06, F0-18)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-071 | El adaptador de consola cumple el contrato. FR-AUTH-01 | A | Mensaje ficticio | Enviar con el adaptador de consola | Acepta el envío y no escribe secretos | EV-A | — |
| P0-072 | El adaptador falso reproduce los tres errores | A | Configuración del adaptador falso | Provocar rechazado, no disponible y resultado incierto | Cada uno se traduce al tipo de error correcto | EV-A | — |
| P0-073 | La clave de idempotencia se conserva en los reintentos. diseño §9.2 | A | Adaptador falso con fallo temporal | Reintentar un envío | Todos los intentos usan la misma clave | EV-A | — |
| P0-074 | Mapeo de errores del adaptador de n8n | A | Servidor HTTP falso | Responder 4xx, 5xx y cortar la conexión | 4xx: rechazado; 5xx y conexión cortada: no disponible | EV-A | DP-03 |
| P0-075 | Tiempo agotado y secreto del adaptador de n8n | A | Servidor falso que no responde | Enviar con tiempo límite corto; revisar registros | «Resultado incierto»; el secreto compartido no aparece | EV-A | DP-03 |
| P0-076 | Un correo de prueba llega al buzón. Criterio de salida | M | Buzón de prueba controlado; webhook real | Enviar el correo de prueba y comprobar el buzón | El mensaje se **recibe** en el buzón. Una respuesta del webhook sin recepción no aprueba la prueba | EV-M | DP-03 |
| P0-077 | El enlace de inicio de sesión llega y sirve. FR-AUTH-01 | M | Cuenta de prueba activa; F0-08 disponible | Solicitar enlace, recibirlo en el buzón y usarlo | Llega por el canal real e inicia sesión una sola vez | EV-M (sin el enlace completo) | DP-03 |
| P0-078 | El contrato real del webhook indica si admite la clave de idempotencia. diseño §9.2, R-13 | D | Contrato inspeccionado en F0-18 | Revisar si el flujo de n8n recibe y respeta una clave de idempotencia | Queda registrado, con evidencia, si el contrato la admite o no. Si no la admite, se abre un hallazgo para que el usuario decida | EV-D | DP-03 |
| P0-105 | Dos envíos con la misma clave producen un solo correo. R-13 | M | Contrato que admite la clave (resultado de P0-078); buzón de prueba controlado | Enviar dos veces el mismo mensaje con la misma clave y revisar el buzón | Llega un solo correo. Si P0-078 resolvió que el contrato no la admite, este caso permanece sin aprobar hasta que el usuario decida: se corrige el flujo de n8n o se registra el cambio de alcance en el diseño (la Fase 0 no tiene reintentos automáticos, DP-11) y el caso se retira del plan | EV-M | DP-03 |

### 4.11 Almacenamiento (F0-07, F0-16)

Los casos P0-079 a P0-085 forman la suite de contrato: se ejecutan contra el adaptador local
y, cuando exista, contra el de Graph (P0-086).

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-079 | Guardar devuelve una referencia correcta. FR-STOR-02 | A | Archivo ficticio de contenido conocido | Guardar en una ruta lógica | La referencia indica ruta, tamaño real y SHA-256 correcto | EV-A | — |
| P0-080 | Consultar y archivo inexistente. FR-STOR-02 | A | Archivo guardado | Consultar la ruta guardada y una inexistente | La primera devuelve la misma referencia; la segunda «no existe» | EV-A | — |
| P0-081 | Rutas inválidas. FR-STOR-02 | A | Casos: `..`, ruta absoluta, caracteres no permitidos | Guardar con cada ruta | Se rechazan con el error «ruta inválida»; nada se escribe fuera de la raíz | EV-A | — |
| P0-082 | Se crean las carpetas intermedias. FR-STOR-02 | A | Ruta con tres niveles inexistentes | Guardar | El archivo queda guardado y se puede consultar | EV-A | — |
| P0-083 | Conflicto al existir el elemento. FR-STOR-02 | A | Archivo ya guardado | Guardar de nuevo en la misma ruta | Se aplica la política decidida en DP-06 | EV-A | DP-06 |
| P0-084 | Tamaños límite. FR-STOR-02, NFR-06 | A | Archivos de 0 B y de 20 MB | Guardar y consultar cada uno | Se guardan y el tamaño y el SHA-256 son correctos | EV-A | — |
| P0-085 | Cambiar de adaptador no cambia el código de negocio. FR-STOR-02 AC1 | A | Dos adaptadores (local y de prueba) | Ejecutar el mismo caso de uso cambiando solo `STORAGE_BACKEND` | Mismo resultado observable; el dominio no importa ningún adaptador | EV-A | — |
| P0-086 | El adaptador de Graph cumple el contrato. FR-STOR-02 | A | Carpeta de pruebas de OneDrive; credenciales de prueba | Ejecutar la suite P0-079 a P0-084 | Todas pasan, incluido el límite de 20 MB | EV-A | DP-02 |
| P0-087 | Errores de Graph traducidos. FR-STOR-02 | A | Credenciales inválidas; servicio simulado caído | Guardar en cada caso | «Autenticación o permisos» y «no disponible», no excepciones del proveedor | EV-A | DP-02 |
| P0-088 | Un archivo de prueba se escribe en OneDrive. Criterio de salida | M | App Entra autorizada; carpeta de pruebas | Guardar un archivo y abrirlo en OneDrive; comparar su SHA-256 con el de origen | El archivo existe en la carpeta de pruebas (no en `Productos/`) y su contenido coincide | EV-M | DP-02 |
| P0-089 | La app Entra dedicada está autorizada. Criterio de salida, R-12 | D | Respuesta de IT | Revisar la evidencia de la autorización | Hay constancia de la autorización y de los permisos concedidos | EV-D | DP-02 |

### 4.12 Despliegue (F0-14)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-090 | HTTPS con TLS 1.2 o superior y HSTS. NFR-04 | M | Entorno desplegado | Consultar el certificado, la versión de TLS y la cabecera HSTS | Certificado válido, TLS 1.2+, HSTS presente; una versión inferior se rechaza | EV-I | DP-03 |
| P0-091 | No se atiende en claro. NFR-04 | M | Entorno desplegado | Pedir la aplicación por HTTP | Redirige a HTTPS o rechaza; no devuelve contenido en claro | EV-I | DP-03 |
| P0-092 | PostgreSQL no es accesible desde fuera. NFR-06 | M | Equipo externo al servidor propio | Intentar conectar al puerto de la base | La conexión es rechazada o no responde | EV-I | DP-03 |
| P0-093 | Secretos fuera del repositorio en el despliegue. NFR-04 | D | Archivos de despliegue | Revisar que los secretos se leen del servidor | Ningún secreto versionado | EV-D | DP-03 |
| P0-094 | La aplicación desplegada responde por su dominio. NFR-04 | M | Entorno desplegado | `GET /health` por el dominio con HTTPS | Respuesta 200 con `status: ok` | EV-I | DP-03 |
| P0-106 | La cookie de sesión de la aplicación desplegada es segura. NFR-05 | M | Cuenta ficticia activa con un buzón de prueba controlado; F0-08 y F0-18 disponibles | Solicitar el enlace, recibirlo en el buzón, iniciar sesión y revisar el `Set-Cookie` de la sesión (sin copiar su valor). Al terminar, desactivar la cuenta de prueba | La cookie lleva Secure, HttpOnly y SameSite=Lax. La prueba no altera datos reales | EV-I (atributos, sin valor) | DP-03 |

### 4.13 Respaldo y restauración (F0-15, F0-17)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-095 | El volcado nocturno se genera. NFR-07 | M | Entorno desplegado con datos ficticios | Esperar la ejecución programada y revisar el resultado | Existe un volcado de esa noche con fecha y tamaño plausibles | EV-I | DP-03 |
| P0-096 | Retención de 30 copias. NFR-07 | M | Entorno de pruebas con 30 volcados | Generar el volcado número 31 | Quedan 30; se eliminó el más antiguo | EV-I | DP-03 |
| P0-097 | La verificación semanal detecta una copia dañada. NFR-07 | M | Copia de prueba alterada a propósito | Ejecutar la verificación de integridad | Reporta el daño; con una copia sana reporta éxito | EV-I | DP-03 |
| P0-098 | Restauración completa dentro del RTO. NFR-07 | M | Volcado de datos ficticios; base y entorno distintos de producción | Restaurar; comparar con el origen, además de los conteos, los valores campo a campo de un conjunto ficticio conocido (usuarios: correo, nombre, estado y fechas; roles; entradas de auditoría: acción, entidad, valores anterior y nuevo, autor y fecha), las relaciones (cada rol apunta a un usuario existente; cada entrada de auditoría con `user_id` apunta a un usuario existente, y las entradas con `user_id` nulo del origen, como el alta inicial hecha por el sistema, se conservan nulas) y la versión del esquema; medir el tiempo | Todo coincide con el origen y el tiempo es de 4 h o menos. Los conteos iguales no bastan. Haber creado el respaldo no basta | EV-M | DP-03 |
| P0-099 | Tras restaurar, la auditoría sigue protegida. FR-AUD-01 AC1 | M | Base restaurada | Con el rol de la aplicación, intentar `UPDATE` y `DELETE` sobre `audit_log` | Rechazados, igual que en P0-061 | EV-M | DP-03 |
| P0-100 | La copia cifrada llega a OneDrive. NFR-07 | M | App Entra autorizada; volcado ficticio | Ejecutar la copia y comprobar OneDrive | El archivo existe en OneDrive con el tamaño esperado | EV-M | DP-02, DP-16 |
| P0-101 | La copia no es legible sin clave y se descifra con ella. NFR-07 | M | Copia en OneDrive | Intentar leerla sin clave; descifrarla con la clave custodiada y comparar el SHA-256 con el volcado | Sin clave no se obtiene contenido; con clave el SHA-256 coincide | EV-M | DP-02, DP-16 |
| P0-102 | Restauración desde la copia de OneDrive. NFR-07 | M | Copia descargada de OneDrive | Descifrar y restaurar en el entorno de restauración; aplicar la misma comparación de P0-098 (valores campo a campo, relaciones y versión del esquema, no solo conteos) | Todo coincide con el origen | EV-M | DP-02, DP-16 |
| P0-103 | El procedimiento de respaldo y restauración está documentado. NFR-07 | D | Documento del procedimiento | Revisar pasos, responsables y custodia de la clave | Cualquier persona autorizada puede seguirlo; el secreto no está escrito | EV-D | DP-16 |

### 4.14 Cierre (F0-19)

| ID | Objetivo y requisito | Tipo | Preparación y datos | Pasos | Resultado esperado | Evidencia | Dep. externa |
|---|---|---|---|---|---|---|---|
| P0-104 | Revisión de los criterios de salida y demostración breve. Maestro §11 | D | Registro de la sección 6 con los casos P0-001 a P0-103 y P0-105 a P0-155 en `APROBADA`; F0-01 a F0-18 `COMPLETADA` | Contrastar cada criterio de salida de la sección 5 (punto 3) con el estado de sus casos y realizar la demostración breve | Todos los casos anteriores están aprobados con evidencia y la demostración se realizó. Su resultado se registra y se solicita al usuario la aceptación para completar F0-19 | EV-D | DP-02, DP-03 |

---

## 5. Condiciones para validar la Fase 0

La Fase 0 se considera validada cuando se cumplen **todas** las condiciones siguientes:

1. Los trabajos F0-01 a F0-18 del backlog están `COMPLETADA`.
2. Cada caso de la sección 4, salvo P0-104, está `APROBADA` con su evidencia adjunta, sin
   `NO_EJECUTADA`, `FALLIDA` ni `BLOQUEADA`. Un caso bloqueado por DP-02 o DP-03 impide cerrar
   la fase (coherente con F0-19: no se cierra con criterios de salida aplazados).
   P0-104 comprueba lo anterior y la demostración; al aprobarse, el usuario acepta por escrito
   y F0-19 pasa a `COMPLETADA`. P0-104 no forma parte de su propia condición.
3. Criterios de salida del maestro y casos que los demuestran:
   - FR-AUTH-01/02/03: P0-013 a P0-056.
   - FR-AUD-01 (usuarios y roles): P0-057 a P0-067.
   - FR-STOR-02 (AC1): P0-079 a P0-088.
   - NFR-04: P0-003, P0-090, P0-091, P0-093, P0-094.
   - Cierre: P0-104 (comprueba los casos anteriores y la demostración).
   - NFR-05: P0-021, P0-031, P0-037 a P0-041, P0-106.
   - Correo, idempotencia: P0-078 y P0-105.
   - NFR-07, parte de base de datos (maestro v2.12): P0-095 a P0-103.
   - App Entra autorizada: P0-089.
   - Un correo de prueba **recibido**: P0-076.
   - Un archivo de prueba escrito en OneDrive: P0-088.
4. La suite automática pasa en un commit identificado, registrado en cada ejecución.
5. Los hallazgos P0 y P1 relacionados están resueltos; los demás están identificados y el
   usuario registró por escrito su aceptación o aplazamiento (proceso §4).
6. Ninguna evidencia contiene secretos, tokens, PIN ni enlaces completos.
7. El usuario aprueba la validación.

---

## 6. Registro de ejecución

Los resultados de cada ejecución (fecha, ambiente, commit y evidencia) se llevan en el sistema de
seguimiento del equipo y en los registros de GitHub Actions; no se versionan en este repositorio.
Cada caso de la sección 4 usa el estado `NO_EJECUTADA`, `APROBADA`, `FALLIDA` o `BLOQUEADA`.
`BLOQUEADA` exige indicar la dependencia (`DP-xx`) que la causa. Una prueba no ejecutada se
informa como pendiente, nunca como aprobada.

---

## 7. Observaciones y decisiones para el usuario

- **O-1 (resuelta el 2026-11-23).** NFR-07 se exige en la Fase 0 solo en su parte de base de
  datos y copia cifrada; las instantáneas de archivos (restic) y la restauración completa de
  base y archivos son criterio de la Fase 2. Registrado en el maestro v2.12 y en el diseño.
- **O-2.** FR-AUTH-02 AC2 y la parte de lote de AC1 no se pueden comprobar hasta las fases 1 y 2
  (sección 3.2).
- **O-3.** NFR-06 incluye «actualización mensual de dependencias»: es un proceso continuo, no
  una prueba de la fase, y no tiene caso. Si se quiere comprobarlo, hay que definir cómo.
- **O-4 (resuelta el 2026-11-23).** La visibilidad de errores al SUPERVISOR es una pantalla
  (DP-20), registrada en el diseño y en el backlog. P0-070 la prueba.
- **O-5.** El diseño no define la respuesta ante un correo con formato inválido en la
  solicitud de enlace. P0-015 cubre el rechazo de la creación de usuarios; para la solicitud
  de enlace se decide al especificar F0-08.
- **O-6.** No se fijó un umbral de cobertura de código para la Fase 0 (el 90 % de NFR-11 es del
  motor de cálculo, Fase 1). La cobertura se mide con pytest-cov solo como información.

**Decisiones que condicionan casos** (se resuelven al especificar cada trabajo): DP-02
(P0-086 a P0-089, P0-100 a P0-102), DP-03 (P0-074 a P0-078, P0-090 a P0-099, P0-105, P0-106, P0-119 a P0-122, P0-126), DP-06
(P0-083), DP-07 (P0-025, P0-051, P0-066), DP-08 (P0-017, P0-018), DP-09 (P0-043), DP-13
(P0-032, P0-033), DP-16 (P0-100 a P0-103), DP-18 (P0-055, P0-056,
P0-070), DP-19 (P0-027, P0-049 a P0-051).

Decisiones de la spec de F0-04 (D-n de `specs/F0-04_usuarios-roles/spec.md`) **confirmadas por el usuario el 2026-12-10**: D-1 (P0-138), D-2 (P0-139), D-3 (P0-140), D-4 (P0-141, P0-142), D-5 (P0-143, P0-145), D-6a (P0-131, P0-152), D-6b (P0-130, P0-154), D-7 (P0-129), D-8 (P0-136, P0-144), D-11 (P0-130, P0-153), D-12 (P0-130, P0-154), D-13 (P0-155). D-9 y D-10 no condicionan casos propios (D-10 en P0-144). No quedan decisiones de F0-04 pendientes.
