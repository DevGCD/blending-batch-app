# Diseño funcional y técnico — Fase 0 (Fundamentos)

| Campo | Valor |
|---|---|
| Estado | Aprobado; las decisiones abiertas de §12 siguen vigentes |
| Fuente de requisitos | `docs/Master_Document.md` v2.14 (se citan por identificador; no se copian) |
| Proceso | `docs/Proceso_Desarrollo.md` |
| Alcance | Solo Fase 0. No define funcionalidades, backlog ni diseño detallado de fases posteriores |

**Convención de etiquetas.** Cada afirmación relevante se marca así:
- **[HECHO]**: comprobado en el repositorio o en el maestro.
- **[PROPUESTA]**: diseño sugerido, sujeto a decisión del mantenedor.
- **[PENDIENTE]**: depende de una decisión o verificación (ver §12).

**Términos poco familiares**
- *Puerto*: interfaz que define lo que un módulo necesita del exterior (por ejemplo, "guardar un archivo").
- *Adaptador*: código que implementa un puerto con una tecnología concreta (por ejemplo, Microsoft Graph).
- *Magic link*: enlace de un solo uso enviado por correo para iniciar sesión sin contraseña.
- *Hash*: huella irreversible de un secreto; se guarda en lugar del secreto.
- *CSRF*: ataque que hace que el navegador de un usuario autenticado envíe una petición no deseada; se evita con un token por sesión.
- *Idempotencia*: repetir una operación con la misma clave no produce un segundo efecto (por ejemplo, un segundo correo).
- *Migración*: script versionado que cambia la estructura de la base de datos.
- *RTO*: tiempo máximo aceptable para recuperar el servicio (4 h según NFR-07).

---

## 1. Alcance y requisitos relacionados

### 1.1 Objetivo de la fase
Dejar listos los cimientos técnicos y de seguridad sobre los que se construirán las fases siguientes: acceso por magic link con roles, administración de usuarios, registro de auditoría base, contratos de almacenamiento y correo, respaldos y pruebas automatizadas. [HECHO: maestro §11, fase 0]

### 1.2 Requisitos de la fase

| Requisito | Resumen | Cobertura en este documento |
|---|---|---|
| FR-AUTH-01 | Acceso sin contraseña con enlace de un solo uso, sesión y PIN | §6 |
| FR-AUTH-02 | Permisos por rol | §6.4 |
| FR-AUTH-03 | Administración de usuarios y roles | §6.4, §8 |
| FR-AUD-01 | Registro de auditoría (en Fase 0: tabla y eventos de usuarios y roles) | §7, §8 |
| FR-STOR-02 | Abstracción de la ubicación de almacenamiento (AC1; el script de migración, AC2, corresponde a la migración a SharePoint) | §9.1 |
| NFR-04, NFR-05, NFR-06 | Transporte, sesiones y endurecimiento | §6, §10 |
| NFR-07 | Respaldos y recuperación | §10.3 |
| NFR-08 (parcial) | Marcas de tiempo en UTC, mostradas en America/Chicago | §7.1 |
| NFR-11, NFR-14 | Integración continua con pruebas; errores registrados y visibles | §11, §10.4 |
| R-12 | Retraso en la autorización de IT de la app Entra | §12 |

Criterios de salida de la fase [HECHO: maestro §11]: FR-AUTH-01/02/03, FR-AUD-01 (usuarios y roles), FR-STOR-02 y NFR-04/05/07 cumplidos; app Entra autorizada; un correo de prueba recibido y un archivo de prueba escrito en OneDrive. Con la v2.11, el script de migración a SharePoint ya no es criterio de la fase. Con la v2.12, NFR-07 se exige en la Fase 0 solo en su parte de base de datos (volcado nocturno, copia cifrada en OneDrive, verificación de integridad y restauración probada); las instantáneas de los archivos de lote y la restauración completa de base y archivos son criterio de la Fase 2.

### 1.3 Fuera de alcance de este documento
Fórmulas, cálculo, lotes, mediciones, documentos PDF, liberación, informes, lista de distribución (FR-NOTI-02), carpetas de lote (FR-STOR-01, 03, 04) y el worker de cierre confiable (FR-DOC-07, requisito de Fase 2), todos de fases 1 a 3. La infraestructura del worker y de la tabla `outbox_job` queda excluida de la Fase 0 por decisión del mantenedor (DP-11, resuelta el 2026-11-20): se construye en la Fase 2.

---

## 2. Estado del proyecto

### 2.1 Existente [HECHO]
- Repositorio Git con rama `main` y flujo de integración continua en GitHub Actions.
- `app/main.py`: aplicación FastAPI con un único endpoint `GET /health`.
- Configuración por entorno (`app/config.py`), capa de acceso a datos con SQLAlchemy y Alembic, transacciones por petición y marcas de tiempo en UTC.
- Módulo de usuarios y roles (dominio, casos de uso y persistencia en PostgreSQL), sin API HTTP.
- Pruebas unitarias y de integración con pytest.
- `scripts/build_docs.py` y la documentación maestra con 15 diagramas; `CLAUDE.md`, `AGENTS.md` y los skills de proceso.

### 2.2 No existe todavía [HECHO]
Autenticación y sesiones, auditoría, adaptadores de correo y almacenamiento, frontend, Dockerfile de la aplicación, entorno de despliegue y cualquier módulo de las fases 1 a 3.

### 2.3 Declarado en el maestro pero no verificado [PENDIENTE de verificación]
- Servidor propio, Docker Compose, PostgreSQL 18, proxy (Caddy o Traefik) y dominio con HTTPS: el maestro los describe como el destino. La infraestructura de producción no se asume verificada ni funcional.
- n8n con el flujo EWS de correo: no se ha inspeccionado su webhook ni su contrato. No se asume que funcione.
- Autorización de la app Entra dedicada y acceso a Microsoft Graph: dependen de un tercero y están pendientes (maestro §8.1, R-12).
- Almacenamiento: puede ser OneDrive o SharePoint; la decisión depende del despliegue. La Fase 0 usa OneDrive y la selección se hace por configuración.
- Acceso al servidor, Docker, PostgreSQL, n8n y dominio: lo verifica el mantenedor durante la construcción, o antes si el diseño lo necesita.

### 2.4 Discrepancias resueltas
- **Versión de Python:** se continúa con **Python 3.14**. → DP-01 (resuelta).
- **Roles con PIN:** FR-AUTH-01 AC6 lo exige a ADMIN, SUPERVISOR, FORMULA_ADMIN y RELEASE_APPROVER; el diagrama `04_seq_login_magic_link.mmd` se ajustó para seguir el requisito. → DP-14 (resuelta).
- **FR-STOR-02 en la fase 0:** el script de migración a SharePoint pasa a AC2; AC1 (selección del almacenamiento por configuración) queda en la Fase 0. → DP-12 (resuelta).

---

## 3. Arquitectura

### 3.1 Estilo [HECHO: maestro §8.1, v2.10]
Monolito modular con enfoque hexagonal y principios SOLID, sin sobreingeniería: una abstracción se introduce solo con utilidad clara (segunda implementación real, frontera de prueba o dependencia externa).

### 3.2 Módulos de la Fase 0 [PROPUESTA]

| Módulo | Responsabilidad | Requisitos |
|---|---|---|
| `auth` | Usuarios, roles, magic links, sesiones, PIN y permisos | FR-AUTH-01/02/03 |
| `audit` | Registro append-only y su consulta/exportación | FR-AUD-01 |
| `storage` | Puerto de almacenamiento y sus adaptadores | FR-STOR-02 |
| `notifications` | Puerto de correo y su adaptador | FR-AUTH-01 (envío del enlace) |

Los demás módulos del maestro (fórmulas, lotes, etc.) no se crean hasta su fase.

### 3.3 Capas y dirección de dependencias [PROPUESTA]
Dentro de cada módulo:

1. **Dominio:** reglas y entidades (por ejemplo, "un enlace expira a los 15 min y se usa una vez"). No importa FastAPI, SQL ni clientes externos.
2. **Aplicación (casos de uso):** orquesta el dominio y habla con el exterior solo mediante **puertos**.
3. **Puertos:** interfaces pequeñas, propiedad del módulo que las necesita.
4. **Adaptadores:** de entrada (rutas HTTP) y de salida (PostgreSQL, Graph, n8n). Implementan los puertos.

Regla de dependencia: adaptadores → aplicación → dominio. Nunca al revés. La **raíz de composición** (`app/main.py`) es el único lugar que conoce las implementaciones concretas y las inyecta.

Entre módulos: solo por sus interfaces públicas (por ejemplo, `auth` registra eventos mediante un puerto de auditoría; no escribe en la tabla de `audit`).

### 3.4 SOLID aplicado a la fase [PROPUESTA]
- **S:** el caso de uso "solicitar enlace" no envía correos ni toca SQL; usa los puertos de correo y de repositorio.
- **O:** cambiar de almacenamiento (servidor propio → OneDrive → SharePoint) o de canal de correo se hace con otro adaptador, sin editar el dominio.
- **L:** el adaptador temporal y el de Graph cumplen el mismo contrato; las pruebas se ejecutan contra ambos (§11).
- **I:** puertos mínimos: el de almacenamiento no incluye operaciones que ningún requisito usa (§9.1).
- **D:** casos de uso dependen de puertos, no de `httpx`, `psycopg` ni de Graph.

---

## 4. Organización inicial del código [PROPUESTA]

Se crea de forma progresiva: cada carpeta aparece cuando existe código que la necesita.

```text
app/
  main.py              raíz de composición (existe)
  config.py            lectura de configuración y secretos
  modules/
    auth/              domain/ application/ ports.py adapters/
    audit/             domain/ application/ ports.py adapters/
    storage/           ports.py adapters/   (sin dominio propio en Fase 0)
    notifications/     ports.py adapters/
  shared/              solo lo usado por dos o más módulos (reloj, identificadores)
migrations/            scripts de base de datos (Alembic, aprobado en DP-05)
tests/                 unit/ integration/ security/ — espejo de los módulos
frontend/              aplicación React + Vite (DP-04); se crea con la primera pantalla
```

Criterios:
- `storage` y `notifications` no tienen dominio en esta fase; no se crean capas vacías.
- `shared` no es un cajón de sastre: un elemento entra cuando lo usan dos módulos.
- El frontend es una aplicación independiente que consume la API por HTTPS y no contiene reglas de negocio. Las reglas de seguridad (sesión, CSRF, permisos) las aplica siempre la API.

---

## 5. Entornos

| Entorno | Propósito | Base de datos | Almacenamiento | Correo | Datos |
|---|---|---|---|---|---|
| Desarrollo (aplicación en el equipo local) | Construir y probar a mano | PostgreSQL de desarrollo en el servidor propio, por túnel SSH (§5.1; decidido, **instalación pendiente**) | Adaptador local en `data/` (ignorado por Git) | Adaptador de consola o webhook de prueba | Ficticios |
| Pruebas (local y CI) | Pruebas automáticas | Base temporal creada y destruida por la ejecución. Local: en la instancia de desarrollo del servidor propio, con credenciales y bases de pruebas separadas de las de desarrollo. CI: PostgreSQL temporal propio, sin acceso al servidor propio | Adaptador local o carpeta de prueba en OneDrive (integración) | Adaptador falso; webhook de prueba solo en integración | Ficticios |
| Producción (servidor propio) | Uso real | PostgreSQL en el servidor propio, no expuesto a internet (NFR-06) | OneDrive por Graph; temporal en servidor propio hasta que IT autorice (sin datos reales de producción) | n8n/EWS | Reales |

Reglas [HECHO/PROPUESTA]:
- La variable `APP_ENV` (existente) selecciona el perfil; los adaptadores se eligen por configuración.
- Ningún entorno distinto de producción usa credenciales de producción ni escribe en su carpeta de OneDrive.
- Las pruebas de integración con Graph usan una carpeta de pruebas separada, nunca `Productos/`.

### 5.1 PostgreSQL de desarrollo para F0-03 (DP-03, parte de desarrollo)

**Decisión aprobada.** **Instalación y comprobación pendientes.**

- No se instala PostgreSQL ni Docker en la PC de desarrollo.
- PostgreSQL de desarrollo se ejecuta con Docker Compose en el servidor propio existente, con proyecto, red y volumen propios.
- La aplicación local se conecta por túnel SSH.
- PostgreSQL se publica únicamente en la interfaz loopback del servidor propio (NFR-06).
- Las credenciales y las bases de desarrollo y de pruebas están separadas.
- La CI usa un PostgreSQL temporal propio y no accede al servidor propio.
- Los proyectos de n8n y los demás servicios del servidor propio se conservan.

El servidor propio se usa ahora para **alojar la base de desarrollo**. El despliegue de la aplicación en producción y su base **siguen fuera del alcance de F0-03** (F0-14). La instancia de desarrollo no es la de producción y solo contiene datos ficticios.

Decidido en el plan técnico de F0-03 (`specs/F0-03_acceso-datos/plan.md`), pendiente de instalar y comprobar: PostgreSQL 18.7 (imagen `postgres:18.7-trixie`); puerto `127.0.0.1:15432` en el servidor propio y en el extremo local del túnel; 1 CPU y 768 MiB de memoria; usuario SSH `<usuario-tunel>` sin privilegios de administración ni de Docker; y bases temporales creadas por una credencial de pruebas sin privilegios de administración ni acceso a la base de desarrollo. El detalle está en el plan.

---

## 6. Usuarios, roles, sesiones, magic links y PIN

### 6.1 Roles [HECHO: maestro §3, FR-AUTH-02]
ADMIN, SUPERVISOR, FORMULA_ADMIN, RELEASE_APPROVER y VIEWER. Un usuario puede tener varios. Inicialmente el único ADMIN es el Supervisor de Blending. Las personas concretas no se registran en este documento: se cargan como datos (§6.6).

### 6.2 Recorrido: iniciar sesión [HECHO: FR-AUTH-01; secuencia 04]

1. El usuario escribe su correo y envía la solicitud.
2. El sistema responde **siempre con el mismo mensaje neutro**, exista o no la cuenta (AC1).
3. Si el correo está registrado, activo y no excede el límite: se genera un token aleatorio, se guarda **solo su hash SHA-256** con vencimiento de 15 min y se envía el enlace por el puerto de correo.
4. Al abrir el enlace (GET) se muestra una página con el botón «Sign in»; el GET **no consume** el token (AC3).
5. Al pulsar el botón (POST) se valida: el token existe, no está usado, no está vencido **y el usuario sigue activo en ese momento** [PROPUESTA, cierra el caso «solicitar enlace → desactivar usuario → usar el enlace», FR-AUTH-03 AC1]. Si todo es válido, el token se marca usado y la sesión se crea en **una misma transacción** que vuelve a comprobar que el usuario está activo, de modo que una desactivación concurrente no deja pasar una sesión nueva.
6. Si no es válido (incluido un usuario desactivado): el mismo mensaje «enlace expirado» y se ofrece solicitar otro (AC2). No se distingue la causa, para no revelar el estado de la cuenta (AC1). Al solicitar otro enlace, un usuario desactivado recibe la respuesta neutra sin correo (paso 3).

Validaciones: correo con formato válido y normalizado (minúsculas, sin espacios); máximo 5 solicitudes por correo por hora (AC4); límites adicionales por IP (NFR-06; umbrales en DP-19). Las solicitudes rechazadas se registran (AC4; destino del registro: DP-07).

**Protección de las peticiones previas a la sesión (CSRF) [PROPUESTA, NFR-05].** La solicitud de enlace (paso 1) y la confirmación (paso 5) cambian estado antes de que exista una sesión, así que no pueden usar el token por sesión de §6.3. Se protegen así:

1. **Token previo a la sesión (double submit):** al cargar la aplicación, la API entrega una cookie `__Host-csrf` (Secure, SameSite=Lax, sin atributo Domain) con un valor aleatorio firmado con `SECRET_KEY`. El frontend lo reenvía en una cabecera; la API compara ambos valores y la firma. Sin cabecera o con valores distintos: 403.
2. **Origen:** la API acepta estas peticiones solo si `Origin` (o `Referer`) coincide con `APP_BASE_URL`.
3. **Tipo de contenido:** solo `application/json`, de modo que un formulario HTML de otro sitio no puede enviarlas.
4. **Al crear la sesión** se emite un token CSRF nuevo, ligado a la sesión, y la cookie previa deja de usarse (evita la fijación de sesión). Desde ahí rige el token por sesión de §6.3.

### 6.3 Sesión y PIN

| Aspecto | Regla | Origen |
|---|---|---|
| Duración | Hasta 12 h; hasta 30 días si el dispositivo se marca como de confianza. Se interpreta como límite absoluto desde la creación [PROPUESTA: DP-13] | FR-AUTH-01 AC5 |
| Cierre de sesión | Invalida la sesión en servidor | AC5 |
| Cookie | HttpOnly, Secure, SameSite=Lax | NFR-05 |
| CSRF | Token por sesión exigido en toda petición autenticada que cambia estado; el frontend React lo envía en una cabecera [PROPUESTA]. Antes de la sesión rige el mecanismo de §6.2 | NFR-05 |
| Bloqueo por inactividad | Tras 1 h sin actividad, ADMIN, SUPERVISOR, FORMULA_ADMIN y RELEASE_APPROVER deben introducir su PIN (4–6 dígitos). VIEWER no usa PIN | AC6 |
| PIN | Se guarda con hash. 5 intentos fallidos cierran la sesión y exigen un enlace nuevo | AC7 |
| Límite de intentos de PIN por correo e IP | [PROPUESTA] Cada verificación de PIN se registra en `auth_attempt` (tipo PIN). Además del límite de 5 por sesión, se limita el número de intentos por correo y por IP en una ventana de tiempo, aunque el atacante abra sesiones nuevas. Al superarlo, la API responde 429 y no evalúa más PIN hasta que termine la ventana; el límite se registra. Umbrales y ventana: DP-19 | NFR-06 |
| Restablecer PIN | Solo mediante un enlace de inicio de sesión | AC7 |
| Desactivación de usuario | Sus sesiones se revocan en ≤ 1 min, y sus enlaces pendientes dejan de ser válidos porque el consumo del enlace comprueba que el usuario sigue activo (§6.2) | FR-AUTH-03 AC1 |

Brecha del maestro: no dice cuándo se crea el PIN por primera vez. [PROPUESTA] Tras el primer inicio de sesión de un usuario cuyo rol exige PIN, la app le pide crearlo antes de continuar. → DP-09.

### 6.4 Permisos de la fase [HECHO: FR-AUTH-02/03, FR-AUD-01 AC2]

| Acción | ADMIN | SUPERVISOR | FORMULA_ADMIN | RELEASE_APPROVER | VIEWER |
|---|---|---|---|---|---|
| Solicitar enlace, iniciar y cerrar sesión, desbloquear con PIN | Sí | Sí | Sí | Sí | Sí (sin PIN) |
| Crear/desactivar usuarios y asignar roles | Sí | No | No | No | No |
| Consultar y exportar el registro de auditoría | Sí | No | No | No | No |

Notas: el Supervisor tiene los roles SUPERVISOR y ADMIN, de modo que obtiene ambas columnas. Las acciones sobre lotes y fórmulas se añaden en sus fases; el principio ya fijado es que la API devuelve 403 a quien no tenga el rol y la UI oculta la acción.

### 6.5 Errores del acceso [PROPUESTA]

| Situación | Respuesta | Registro |
|---|---|---|
| Correo desconocido, inactivo o con límite excedido | Mensaje neutro idéntico al éxito | Intento registrado (DP-07) |
| Enlace usado, vencido o inexistente | «Enlace expirado» y opción de nuevo enlace | Intento registrado |
| Sesión inexistente o vencida | 401; vuelve a iniciar sesión | — |
| Sesión bloqueada por inactividad | Solicitud de PIN (respuesta distinguible de 401) | — |
| PIN incorrecto (1–4) / 5.º intento | Error con intentos restantes / sesión cerrada | Sí |
| Sin permiso para la acción | 403 | Sí, en acciones sensibles |
| Petición sin token CSRF válido | 403 | Sí |
| Límite de peticiones excedido | 429 | Sí |
| Fallo al enviar el correo | Mensaje neutro al usuario; el error se registra técnicamente y se hace visible al SUPERVISOR (NFR-14) | Sí |

### 6.6 Alta inicial [PARCIAL: DP-08]
El primer ADMIN es el Supervisor de Blending [HECHO: decisión del mantenedor]. Se necesita crearlo antes de que exista la pantalla de administración. [PROPUESTA] Un comando de línea de órdenes o una variable de configuración crea ese usuario una sola vez; el alta queda en el registro de auditoría. Los demás usuarios se crean desde la app por un ADMIN.

---

## 7. Modelo inicial de datos [PROPUESTA, basada en `09b_er_batches.mmd`]

Solo las entidades de la Fase 0. Tipos indicativos; el esquema definitivo se fija en el plan técnico de cada paso.

### 7.1 Convenciones
- Identificadores `uuid`. Marcas de tiempo `timestamptz` guardadas en UTC y mostradas en America/Chicago (NFR-08).
- Correos en minúsculas, únicos.
- Nada se borra físicamente en `app_user` ni en las tablas de enlaces y sesiones: se desactiva o se revoca. [HECHO: decisión del mantenedor, D-8 de la spec de F0-04; «hecho» significa decidido, no implementado: no hay código] Retirar un rol elimina su fila de `user_role`; los usuarios no se eliminan. F0-04 entrega el evento al puerto de auditoría y F0-05 implementa su persistencia (§8.1).

### 7.2 Entidades

**`app_user`** (el ER del maestro la llama `USER`; se evita ese nombre por ser palabra reservada en SQL)

| Campo | Restricción esencial |
|---|---|
| `id` | PK |
| `email` | único, minúsculas, obligatorio |
| `full_name` | obligatorio |
| `active` | obligatorio, por defecto verdadero |
| `pin_hash` | nulo hasta crear el PIN; nunca el PIN |
| `created_at`, `deactivated_at` | `deactivated_at` nulo mientras esté activo |

El campo `initials` del ER pertenece a la firma (Fase 2) y se difiere.

**`user_role`** — `user_id` FK + `role` (uno de los cinco), clave primaria compuesta (`user_id`, `role`). [HECHO: decisión del mantenedor, DP-10] Un usuario puede tener varios de los cinco roles; la tabla sustituye la cadena `roles` del ER para poder validar y consultar.

**`login_token`** — `id`, `user_id` FK, `token_hash` (único), `created_at`, `expires_at` (= creación + 15 min), `used_at` nulo, `requested_ip`.

**`app_session`** — `id`, `user_id` FK, `token_hash` (único), `csrf_token_hash`, `created_at`, `expires_at`, `last_activity_at`, `trusted` (bool), `locked` (bool), `pin_failures` (entero ≥ 0), `revoked_at` nulo.

**`auth_attempt`** — `id`, `at`, `email_normalized`, `ip`, `kind` (solicitud de enlace, verificación, PIN), `outcome`. Sirve para los límites de AC4 y NFR-06. Su relación con el registro de auditoría se decide en DP-07.

**`audit_log`** (tal como el ER) — `id`, `user_id` FK (nulo para acciones del sistema, por ejemplo el alta inicial), `at`, `action`, `entity`, `entity_id`, `old_value`, `new_value`, `reason`. [PROPUESTA] `old_value` y `new_value` en JSON.

### 7.3 Relaciones
`app_user` 1—N `user_role`, `login_token`, `app_session`, `audit_log`.

### 7.4 Restricciones transversales
- Los secretos (token de enlace, token de sesión, PIN) solo existen como hash.
- `audit_log` es append-only: el rol de base de datos de la aplicación recibe permiso de inserción y lectura, **sin** actualización ni borrado [PROPUESTA: complementa la garantía en código, AC1 de FR-AUD-01].
- Toda modificación de usuarios o roles y su entrada de auditoría se confirman en la **misma transacción**.
- [HECHO: decisión del mantenedor, DP-11] Sin `outbox_job`, `notification`, `distribution_list` ni tablas de lote en la Fase 0: pertenecen a la Fase 2 según los requisitos que las usan. El worker se añade en la Fase 2 como otro proceso del mismo código.

---

## 8. Auditoría inicial

### 8.1 Acciones registradas en la fase [HECHO: FR-AUTH-03 AC2, FR-AUD-01]

| Acción | Entidad | Valores anterior / nuevo | Motivo |
|---|---|---|---|
| Usuario creado | `app_user` | — / datos del usuario | opcional |
| Usuario desactivado | `app_user` | `active` verdadero / falso | recomendado |
| Rol asignado / retirado | `user_role` | lista de roles antes / después | opcional |
| Alta inicial del primer ADMIN | `app_user` | — / datos | el sistema es el autor |

[HECHO: decisión del mantenedor, DP-15] La reactivación de un usuario y el cambio de correo o nombre quedan **fuera del alcance actual** de F0-04 y F0-10: el maestro solo menciona «agregar o desactivar» (FR-AUTH-03). Incorporarlos requeriría una decisión nueva.

### 8.2 Eventos de seguridad [PENDIENTE: DP-07]
Solicitudes rechazadas (AC4), PIN fallido, cierre de sesión por intentos y bloqueos de límite se deben «registrar» (AC4, R-05), pero FR-AUD-01 define el registro de auditoría para acciones sobre datos, no para inicios de sesión. Opciones: guardarlos en `audit_log` o en un registro de seguridad aparte.

### 8.3 Consulta y exportación
Solo ADMIN (AC2). [PROPUESTA] Listado paginado con filtro por fecha, usuario y acción, y exportación a CSV (el formato no está definido en el maestro). El registro técnico del servidor no sustituye a esta auditoría (AC3).

---

## 9. Contratos mínimos de integración

Cada contrato es un puerto. Se definen solo las operaciones que un requisito de la fase usa.

### 9.1 Almacenamiento [PROPUESTA; requisito FR-STOR-02]

| Operación | Entrada | Resultado |
|---|---|---|
| `guardar` | ruta lógica relativa, contenido, tipo MIME | referencia: id del elemento, ruta, tamaño, SHA-256 |
| `consultar` | ruta lógica | la misma referencia, o «no existe» |

Decisiones de diseño:
- La ruta lógica es independiente del proveedor (`Productos/...`), así que cambiar de OneDrive a SharePoint es solo configuración.
- `guardar` crea las carpetas intermedias (FR-STOR-01 AC1).
- **No hay operación de borrado**: FR-STOR-03 prohíbe borrar registros de lote. La limpieza de pruebas se hace en la carpeta de pruebas, fuera del contrato.
- Leer y listar se añaden cuando un requisito los use (por ejemplo, la verificación nocturna de FR-STOR-01 AC4, Fase 2).

Errores (como tipos propios, no excepciones del proveedor):

| Error | Significado | Reintento |
|---|---|---|
| No disponible | Red o servicio caído | Sí |
| Autenticación o permisos | Credenciales inválidas o app sin autorizar | No; requiere intervención |
| Ruta inválida | Caracteres o ruta no permitidos | No |
| Conflicto | El elemento ya existe y la política de sobrescritura no lo permite | No; política en DP-06 |

Adaptadores:
- **Local** [PROPUESTA]: carpeta bajo `data/`, para desarrollo, pruebas y el uso temporal en el servidor propio.
- **Graph** [PROPUESTA]: Microsoft Graph con la app Entra dedicada y credenciales de cliente. Depende de DP-02. Nota técnica por verificar: la subida simple de Graph tiene un límite de tamaño (del orden de 4 MB); los archivos de hasta 20 MB (NFR-06) pueden requerir una sesión de subida.

Dependencias externas: autorización de IT, identificadores de inquilino, aplicación y unidad, y un secreto de cliente que caduca.

### 9.2 Correo [PROPUESTA; requisito FR-AUTH-01]

| Operación | Entrada | Resultado |
|---|---|---|
| `enviar` | destinatarios, asunto, cuerpo, clave de idempotencia | aceptado por el canal |

Errores:

| Error | Significado | Reintento |
|---|---|---|
| Rechazado | El webhook responde error de petición | No |
| No disponible | Sin conexión o error del servicio | Sí |
| Resultado incierto | Tiempo agotado sin saber si se envió | Solo con la misma clave de idempotencia (R-13) |

Comportamiento en Fase 0: el envío del enlace es directo (secuencia 04), con tiempo límite corto. Si falla, el usuario ve el mensaje neutro y puede pedir otro enlace; el fallo se registra y se hace visible al SUPERVISOR (NFR-14).

Adaptadores: consola (desarrollo y pruebas) y webhook de n8n. Dependencias externas: n8n y EWS, el contrato real del webhook (no inspeccionado, §2.3), un secreto compartido entre la app y n8n [PROPUESTA] y la prueba de recepción de un correo (criterio de salida). → DP-03.

---

## 10. Configuración, secretos, respaldos y recuperación

### 10.1 Configuración [PROPUESTA]
Variables de entorno, leídas en un único punto (`config.py`). Existentes: `APP_ENV`, `APP_NAME`. Propuestas (nombres orientativos):

| Grupo | Variables |
|---|---|
| Aplicación | `APP_BASE_URL` (para construir el enlace), `SECRET_KEY` |
| Base de datos | `DATABASE_URL` |
| Alta inicial | `INITIAL_ADMIN_EMAIL` |
| Almacenamiento | `STORAGE_BACKEND` (local o graph), `STORAGE_LOCAL_ROOT`, `GRAPH_TENANT_ID`, `GRAPH_CLIENT_ID`, `GRAPH_CLIENT_SECRET`, `GRAPH_DRIVE_ID` |
| Correo | `MAIL_BACKEND` (console o n8n), `N8N_WEBHOOK_URL`, `N8N_WEBHOOK_SECRET` |

### 10.2 Secretos [HECHO: NFR-04; PROPUESTA en los detalles]
- Ningún secreto en el repositorio. `.env.example` solo contiene marcadores.
- En producción, los secretos viven fuera del repositorio (variables del servidor o secretos del contenedor) y no se imprimen en registros.
- El secreto de la app Entra caduca: se anota la fecha de vencimiento y la persona responsable de renovarlo.
- La aplicación falla al arrancar si falta un secreto obligatorio del perfil activo.

### 10.3 Respaldos y recuperación [HECHO: NFR-07; alcance de fase PROPUESTO]
- Volcado nocturno de la base en el servidor propio, 30 copias.
- Copia cifrada del volcado en OneDrive (**depende de DP-02**; hasta entonces el riesgo R-07 queda parcialmente cubierto).
- Réplica incremental versionada de los archivos de lote desde OneDrive (restic u otra herramienta): no aplica hasta que existan archivos de lote. Es criterio de salida de la **Fase 2** (maestro v2.12), junto con la restauración completa de base y archivos; el diseño de la Fase 0 solo deja el contrato de almacenamiento compatible.
- Verificación semanal de integridad del repositorio de respaldo.
- Ensayo de restauración completa con datos ficticios dentro de la fase (base y registro de auditoría), con RTO objetivo de 4 h (maestro §11.1, prueba de recuperación).
- Herramienta de cifrado y custodia de la clave → DP-16.

### 10.4 Registros técnicos [HECHO: NFR-14, FR-AUD-01 AC3]
Los errores de aplicación y los correos fallidos se registran y son visibles al SUPERVISOR. Estos registros no sustituyen a la auditoría y no contienen tokens, PIN ni secretos. **La visibilidad al SUPERVISOR es una pantalla de la aplicación** (decisión del mantenedor; DP-20); su diseño se define al especificar F0-13 y F0-12.

---

## 11. Estrategia de pruebas

Principios [HECHO: Proceso §4]: las pruebas verifican comportamientos y requisitos, incluidos errores y límites. Una prueba no ejecutada es pendiente. Las pruebas se escriben junto con cada funcionalidad. El motor de cálculo (cobertura ≥ 90 %) es de Fase 1.

### 11.1 Niveles

| Nivel | Qué prueba | Herramienta |
|---|---|---|
| Unitario | Dominio y casos de uso con puertos falsos (reloj fijo, correo falso, repositorio en memoria) | pytest y pytest-cov (backend; aprobados en DP-05) |
| Integración | Repositorios contra una base PostgreSQL de prueba; adaptador de almacenamiento (local y Graph en carpeta de pruebas); webhook de n8n de prueba | pytest |
| Seguridad | Matriz de roles, límites de peticiones, CSRF, enlaces vencidos y reutilizados, cookies | pytest |
| Contrato | Los dos adaptadores de almacenamiento cumplen el mismo conjunto de pruebas (Liskov) | pytest |
| Frontend | Pruebas de la interfaz React | [PENDIENTE: DP-18] |
| Recuperación | Ensayo de restauración | manual con evidencia |
| CI | Todas las anteriores salvo las que requieren credenciales reales, en cada commit (NFR-11) | **GitHub Actions** (DP-17, resuelta el 2026-12-01): Python 3.14, instala `requirements.txt` y ejecuta las pruebas sin credenciales reales, en Pull Requests hacia `main` y en pushes a `main`; PostgreSQL se añade en F0-03 como servicio temporal propio de la CI, sin acceso al servidor propio (§5.1); sin despliegue automático ni conexiones reales a Graph o n8n |

### 11.2 Trazabilidad a requisitos

| Requisito | Casos mínimos |
|---|---|
| FR-AUTH-01 AC1 | Correo registrado y no registrado producen la misma respuesta |
| AC2 | Enlace vencido (15 min) y enlace reutilizado muestran «expirado» |
| AC3 | Un GET (vista previa o escáner) no inicia sesión; el POST sí |
| AC4 | La solicitud 6.ª en una hora se rechaza y queda registrada |
| AC1/AC2 y FR-AUTH-03 AC1 | Solicitar enlace → desactivar al usuario → usar el enlace: no se crea sesión y se muestra «enlace expirado»; una desactivación concurrente con la confirmación tampoco deja crear sesión |
| NFR-05 (previo a la sesión) | La solicitud de enlace y la confirmación sin cabecera CSRF, con valor distinto o firma alterada, con `Origin` distinto o con tipo de contenido no JSON devuelven 403; con todo correcto se aceptan; al iniciar sesión se emite un token nuevo y el previo deja de valer |
| NFR-06 (PIN) | Más intentos de PIN que el umbral por correo, aun con sesiones nuevas, devuelven 429; lo mismo por IP; al terminar la ventana se vuelve a evaluar; cada bloqueo queda registrado; el límite por sesión (5) sigue aplicando |
| AC5 | Sesión de 12 h, de 30 días con confianza, y logout invalida |
| AC6 | Bloqueo a la hora de inactividad por rol; VIEWER sin PIN |
| AC7 | PIN almacenado con hash; 5 fallos cierran la sesión; reinicio solo por enlace |
| FR-AUTH-02 AC1–2 | VIEWER recibe 403 en acciones restringidas |
| FR-AUTH-03 AC1–2 | Usuario desactivado no recibe enlace y pierde sesión en ≤ 1 min; cada cambio genera auditoría |
| FR-AUD-01 AC1–3 | Sin operación de edición ni borrado, ni en base de datos; solo ADMIN consulta y exporta |
| FR-STOR-02 | Cambiar de adaptador por configuración sin cambiar código del dominio; archivo de prueba escrito en OneDrive (cuando IT autorice) |
| NFR-04/05/06 | HTTPS y HSTS en el entorno desplegado; atributos de cookie; token CSRF; cabeceras de seguridad; base no expuesta |
| NFR-07 | Ensayo de restauración dentro del RTO |
| NFR-08 | Marcas de tiempo en UTC y presentación en America/Chicago, incluido el cambio de horario |

### 11.3 Qué no se puede comprobar todavía
Todo lo que depende de DP-02 (Graph real) y de DP-03 (base de desarrollo en el servidor propio, infraestructura de producción e integración de correo) queda como **pendiente** hasta que esos elementos existan y se comprueben; no se informará como aprobado.

---

## 12. Decisiones pendientes

Estado: **Resuelta**, **Parcial**, **Pendiente** o **En espera** (depende de un tercero).

| ID | Estado | Decisión o verificación | Impacto | Cuándo resolver |
|---|---|---|---|---|
| DP-01 | **Resuelta** | Python 3.14 (decisión del mantenedor) | CI y dependencias usan 3.14 | — |
| DP-02 | **En espera** | Autorización de IT para la app Entra y acceso a Graph: solicitada, sin respuesta (R-12) | Bloquea el adaptador real de OneDrive, la copia cifrada de respaldos y dos criterios de salida | El adaptador local permite avanzar mientras tanto |
| DP-03 | **Parcial** (desarrollo: decidido, instalación pendiente; producción y correo: pendientes) | Tres partes. **(1) Desarrollo (F0-03):** PostgreSQL remoto en el servidor propio según §5.1; decisión aprobada el 2026-12-02; falta instalar y probar. **(2) Producción:** verificar servidor propio, Docker, PostgreSQL de producción, proxy y dominio con HTTPS; la inspección de §2.3 cubre solo una parte. **(3) Correo:** verificar el webhook de n8n/EWS. El usuario tiene acceso directo | (1) Base de desarrollo y pruebas locales; (2) entorno de producción; (3) prueba del correo | (1) Versión, puertos, recursos y usuario SSH: **decididos** en el plan de F0-03 (§5.1); (2) antes del primer despliegue; (3) el contrato del webhook, antes del adaptador de correo |
| DP-04 | **Resuelta** | Frontend: **React + Vite** (decisión del mantenedor; incorporada al maestro v2.11). Detalles en DP-18 | Sesiones y CSRF se aplican en la API; la interfaz es una aplicación aparte | — |
| DP-05 | **Resuelta (aprobada)** | Dependencias del backend aprobadas: SQLAlchemy 2.1, Alembic, psycopg 3 (binario), argon2-cffi, httpx, pytest y pytest-cov (comprobadas como resolubles en Python 3.14). El 2026-12-02 se aprobó además `tzdata` para F0-03 (zonas horarias en Windows; su instalación no se ha comprobado todavía). Se añaden a `requirements.txt` en el primer paso que las use. Jinja2 ya no hace falta con React; `python-multipart` se añadirá en la fase que reciba archivos | Acceso a datos y pruebas | Al añadirlas, en cada paso |
| DP-06 | Pendiente | Política de sobrescritura de archivos en almacenamiento | Contrato de `guardar` | Antes del adaptador de Graph |
| DP-07 | Pendiente | Destino de los eventos de seguridad (auditoría o registro aparte) | Modelo de datos y consulta | Antes de implementar los límites de AC4 |
| DP-08 | **Parcial** | El primer ADMIN es el Supervisor de Blending (que también es el desarrollador). Falta confirmar el mecanismo propuesto: comando único o variable `INITIAL_ADMIN_EMAIL` | Arranque y seguridad iniciales | Antes de la administración de usuarios |
| DP-09 | Pendiente | Momento y forma de crear el PIN por primera vez | Recorrido de acceso (AC6/AC7) | Antes de la especificación del acceso |
| DP-10 | **Resuelta** | Roles como **tabla** `user_role` con clave primaria compuesta `user_id` + `role`; un usuario puede tener varios de los cinco roles (decisión del mantenedor) | Modelo de datos y validación de roles (F0-04) | — |
| DP-11 | **Resuelta** | El worker y `outbox_job` van en la **Fase 2** (decisión del mantenedor): ningún requisito de la Fase 0 los exige y FR-DOC-07 es de la Fase 2. No cambia ningún requisito del maestro | La Fase 0 no incluye el contenedor del worker ni sus pruebas de reintento; el envío del enlace de acceso es directo | — |
| DP-12 | **Resuelta** | El almacenamiento es OneDrive; la migración a SharePoint se hará cuando esté disponible. El maestro v2.11 mueve el script a FR-STOR-02 AC2 (migración a SharePoint, backlog de la Fase 4) y deja AC1 (selección por configuración) en la Fase 0 | R-04 (cuenta personal de OneDrive) sigue vigente | — |
| DP-13 | Pendiente | Duración de sesión: límite absoluto o renovable por actividad | AC5 | Antes de la especificación del acceso |
| DP-14 | **Resuelta** | Diagrama 04 ajustado: el bloqueo por PIN aplica a ADMIN, SUPERVISOR, FORMULA_ADMIN y RELEASE_APPROVER (versión 1.6) | Coherencia del maestro | — |
| DP-15 | **Resuelta** | La reactivación de usuarios y la edición de nombre o correo quedan **fuera del alcance actual** de F0-04 (decisión del mantenedor). Sin cambios en F0-10, que no las incluye | Alcance de FR-AUTH-03 en F0-04 y F0-10 | — |
| DP-16 | Pendiente | Herramienta de cifrado y custodia de la clave de los respaldos | NFR-07 | Antes de activar la copia en OneDrive |
| DP-17 | **Resuelta** | Plataforma de integración continua: **GitHub Actions** (decisión del mantenedor). Alcance: Python 3.14; ejecución en Pull Requests hacia `main` y en pushes a `main`; instalación de `requirements.txt`; pruebas sin credenciales reales; PostgreSQL se incorporará cuando F0-03 lo requiera; sin despliegue automático ni conexiones reales a Graph o n8n. Hoy no existe `.github/`: el flujo se implementa en F0-02 | NFR-11 y la ejecución automática de pruebas | — |
| DP-18 | Pendiente | Detalles del frontend: TypeScript o JavaScript, enrutador, manejo de datos del servidor, biblioteca de componentes, pruebas del frontend y versión de Node.js | Estructura y pruebas de `frontend/`; hoy el repositorio no tiene herramientas de Node | Antes de la primera pantalla |
| DP-19 | Pendiente | Umbrales y ventanas de los límites de NFR-06: intentos de PIN por correo y por IP, y solicitudes de enlace por IP (el límite de 5 por correo y hora de AC4 ya está fijado) | Seguridad y facilidad de uso; cada uno de los umbrales se verifica con una prueba | Antes de la especificación del acceso |
| DP-20 | **Resuelta** | Los errores de aplicación y los correos fallidos se hacen visibles al SUPERVISOR (NFR-14) en una **pantalla** de la aplicación (decisión del mantenedor). Detalle de la pantalla: en la especificación | Backlog F0-13 y F0-12 | — |

---

## 13. Cómo continúa el proceso
Este documento está aprobado como base de la Fase 0 (auditado y aprobado por el mantenedor). Siguiendo `docs/Proceso_Desarrollo.md`, el mantenedor resuelve las decisiones abiertas de §12 cuando corresponda y autoriza el primer paso, que se especifica con el skill `spec`. Este documento no contiene backlog ni especificaciones de funcionalidades.
