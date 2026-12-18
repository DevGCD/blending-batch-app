# Plan técnico «Usuarios y roles: modelo y casos de uso» (trabajo F0-04)

## Estado y referencia a la especificación

**Aprobada e implementada.** Se omite el historial de aprobaciones de esta edición pública.

- Especificación: `specs/F0-04_usuarios-roles/spec.md`.
- Convención: **[A]** decisión acordada (con su fuente); **[P]** propuesta de este plan, que se aprueba con el plan. Las que cambian comportamiento observable o rellenan una regla que la spec no define se separaron como PL-1 a PL-3; el usuario las aceptó tal como se proponían (ver «Decisiones aceptadas»). El resto de las propuestas [P] (PL-4 a PL-9) se aprueban con el plan.
- Alcance: solo lo de la spec. No incluye HTTP, tokens, sesiones de autenticación, PIN, auditoría real, reactivación ni edición de nombre o correo.

## Resumen de la solución

- Módulo `auth` con capas de dominio, aplicación y adaptadores, y dependencias siempre hacia dentro [A: diseño §3.3, §4].
- **Cuatro casos de uso** (crear, desactivar, asignar rol, retirar rol) en una sola clase de aplicación, `UserAdministration`, que recibe por constructor sus dos puertos —repositorio de usuarios y auditoría— y el reloj existente de F0-03 [P].
- **Dominio puro:** roles, correo normalizado y validado, nombre, usuario y errores. Las reglas de estado (desactivado congelado, repeticiones, último rol) viven en el usuario; el recuento de ADMIN activos, que necesita datos de otros usuarios, en el caso de uso [P].
- **Validación del correo sin biblioteca nueva:** expresiones regulares de la biblioteca estándar, que reproducen exactamente las reglas D-6a, D-6b, D-11, D-12 y D-13 [P; evidencia en «Validación del correo»].
- **Persistencia:** tablas `app_user` y `user_role` en la migración `0002_users_roles`, con las restricciones del diseño §7.2 y de DP-10 [A], definidas en SQLAlchemy Core (sin mapeo ORM) para el repositorio PostgreSQL [P].
- **Concurrencia:** todo caso de uso empieza con un candado de aviso (*advisory lock*) de transacción de PostgreSQL, único para la administración de usuarios. Serializa las cuatro operaciones y así el recuento de ADMIN activos, la comprobación del autor y los duplicados se leen sin carreras [P].
- **Transacciones:** los casos de uso no confirman ni revierten. Usan la sesión que reciben dentro de la transacción de quien los invoque: `TransactionalRoute` en F0-10, el comando de F0-05 y, en las pruebas, un asistente que confirma o revierte [A: spec F0-03 D-1; P para el asistente].
- **Auditoría:** un puerto propio de `auth`, `AuditPort.record(event)`, que se invoca una vez por operación aplicada, después de escribir y antes de confirmar. Sin adaptador real hasta F0-05; en las pruebas, dobles [A: backlog F0-04; P para el contrato].

### Dependencias

Ninguna nueva. No se modifica `requirements.txt`: SQLAlchemy 2.1.9, Alembic 1.20.1, psycopg 3.3.9 y la biblioteca estándar de Python 3.14 bastan [A: DP-05].

## Módulos y archivos que se crearán o modificarán

| Archivo | Cambio | Responsabilidad |
|---|---|---|
| `app/modules/__init__.py` | Crear | Paquete de los módulos de negocio |
| `app/modules/auth/__init__.py` | Crear | Paquete; interfaz pública mínima (caso de uso, puertos, errores, roles) |
| `app/modules/auth/domain/__init__.py` | Crear | Paquete |
| `app/modules/auth/domain/errors.py` | Crear | Jerarquía de errores de dominio |
| `app/modules/auth/domain/roles.py` | Crear | `Role` (los cinco, nombres exactos en mayúsculas) y su conversión estricta desde texto |
| `app/modules/auth/domain/email.py` | Crear | Comprobación de ASCII, normalización y validación sintáctica del correo |
| `app/modules/auth/domain/user.py` | Crear | `User` inmutable, normalización del nombre y transiciones (alta, desactivar, asignar, retirar) |
| `app/modules/auth/ports.py` | Crear | `UserRepository`, `AuditPort`, `AuditEvent` y `AuditAction` |
| `app/modules/auth/application/__init__.py` | Crear | Paquete |
| `app/modules/auth/application/user_administration.py` | Crear | `UserAdministration`: los cuatro casos de uso |
| `app/modules/auth/adapters/__init__.py` | Crear | Paquete |
| `app/modules/auth/adapters/postgres_tables.py` | Crear | Tablas `app_user` y `user_role` en SQLAlchemy Core |
| `app/modules/auth/adapters/postgres_user_repository.py` | Crear | Repositorio PostgreSQL sobre una sesión |
| `migrations/versions/0002_users_roles.py` | Crear | Migración de las dos tablas, aplicable y reversible |
| `tests/support/auth_fakes.py` | Crear | Repositorio en memoria, auditoría que registra, auditoría que falla y auditoría que bloquea |
| `tests/support/unit_of_work.py` | Crear | Asistente de pruebas: sesión que confirma al salir bien y revierte ante una excepción |
| `tests/support/temp_database.py` | Modificar | `downgrade` admite una revisión de destino (hoy solo `base`) |
| `tests/unit/test_auth_email.py` | Crear | Normalización, sintaxis, límites y ASCII del correo |
| `tests/unit/test_auth_user_rules.py` | Crear | Nombre, roles y transiciones del usuario |
| `tests/unit/test_auth_user_administration.py` | Crear | Los cuatro casos de uso con dobles |
| `tests/unit/test_auth_architecture.py` | Crear | Dirección de dependencias del módulo y ausencia de rutas HTTP |
| `tests/integration/test_auth_users_postgres.py` | Crear | Repositorio y casos de uso contra PostgreSQL |
| `tests/integration/test_auth_schema_postgres.py` | Crear | Restricciones de la base |
| `tests/integration/test_auth_concurrency_postgres.py` | Crear | Altas simultáneas y último ADMIN |
| `tests/unit/test_migrations.py` | Modificar | La cadena tiene dos revisiones y su cabeza es `0002_users_roles` |
| `tests/integration/test_migrations_postgres.py` | Modificar | Estados de la base tras aplicar y revertir con las tablas nuevas; la revisión rota de prueba pasa a colgar de `0002_users_roles` |
| `docs/Plan_Pruebas.md` | Modificar | Solo la sección 6, al ejecutar |

**No se tocan:** `app/main.py` (la raíz de composición no registra nada hasta que exista HTTP), `app/config.py`, `requirements.txt`, `.env.example`, la CI ni `README.md`. La CI ya ejecuta toda la suite con PostgreSQL (F0-03).

## Flujo de datos y responsabilidades

### Dirección de dependencias [A: diseño §3.3]

`adapters` → `application` → `domain`, y `ports.py` lo conocen la aplicación y los adaptadores. El dominio, la aplicación y los puertos **no importan** SQLAlchemy, FastAPI, psycopg ni `app.config`; la aplicación solo toma de `app.shared` el protocolo `Clock`. Lo comprueba `test_auth_architecture.py`. Entre módulos, `auth` no escribe en tablas de `audit` [A: diseño §3.3].

### Abstracciones que se evitan [P]

- Sin clase base de casos de uso, sin una clase por operación ni «servicio de dominio» aparte: una clase con cuatro métodos que comparten dependencias y el mismo arranque.
- Sin fábrica ni registro de roles: `Role` es una enumeración.
- Sin ORM ni «unidad de trabajo» en producción: la transacción es de quien invoca.
- Sin interfaz para el validador del correo: es una función de dominio pura.

### Arranque común de cada operación [P]

1. `users.lock_administration()`: toma el candado. Es lo primero de la transacción.
2. Lee al autor con `users.get(actor_id)`. Si no existe, está desactivado o no tiene `ADMIN`: `NotAuthorized` (D-1). El error es el mismo en los tres casos.
3. Toma un único `now = clock.now()` para esa operación. Se usa en `created_at`, `deactivated_at` y en el evento.

### Crear un usuario

1. Arranque común.
2. `User.register(...)`: comprueba ASCII, normaliza y valida el correo; normaliza y valida el nombre; convierte los roles (exactos, sin repetir, al menos uno).
3. `users.find_by_email(correo)`: si existe, aunque esté desactivado, `EmailAlreadyRegistered` (D-7).
4. `users.add(usuario)`; después `audit.record(USER_CREATED)` con valor anterior vacío.

### Desactivar

1. Arranque común y lectura del usuario destino (`UserNotFound`).
2. `usuario.deactivated(now)`: `AlreadyDeactivated` si ya lo estaba.
3. Si el destino es ADMIN activo y `users.count_active_admins() == 1`: `LastActiveAdmin` (D-4).
4. `users.mark_deactivated(id, now)`; `audit.record(USER_DEACTIVATED)`.

### Asignar o retirar un rol

1. Arranque común; el texto del rol se convierte (`InvalidRole`); lectura del destino.
2. `usuario.with_role(rol)` o `usuario.without_role(rol)`: `UserDeactivated` (D-3), `RoleAlreadyAssigned` o `RoleNotAssigned` (D-5) y, al retirar, `LastRole` (D-2).
3. Al retirar `ADMIN` de un ADMIN activo con `count_active_admins() == 1`: `LastActiveAdmin` (D-4).
4. `users.add_role` o `users.remove_role`; `audit.record(ROLE_ASSIGNED | ROLE_REMOVED)`. Retirar elimina la fila de `user_role` y el usuario permanece (D-8).

### Orden de comprobación de errores [A: PL-1, aceptada por el usuario]

Cuando una solicitud incumple varias reglas a la vez, el resultado depende del orden. Se propone este, que no cambia ninguna regla aprobada:

1. Autor no autorizado.
2. Entradas inválidas: correo, nombre, roles (formato, vacío, repetidos).
3. Usuario destino inexistente (o correo ya registrado, al crear).
4. Usuario desactivado.
5. Operación repetida o sin cambio.
6. Último rol.
7. Último ADMIN activo.

### Reglas del último ADMIN y su mecanismo [P]

La regla (D-4) es: ninguna operación deja cero ADMIN activos. El mecanismo es el candado del paso 1, que se mantiene hasta confirmar o revertir. Dos operaciones se ejecutan una detrás de otra, y la segunda lee ya el resultado confirmado de la primera.

- Cubre las operaciones mixtas (desactivar frente a retirar `ADMIN`), las propias (un ADMIN que se desactiva o se retira `ADMIN` a sí mismo) y las cruzadas. En las cruzadas la segunda operación ya no tiene un autor autorizado: falla con `NotAuthorized`, y el resultado final sigue teniendo un ADMIN activo.
- Requiere el aislamiento por defecto de PostgreSQL, *READ COMMITTED*: cada sentencia ve lo confirmado hasta ese momento. Una prueba fija ese supuesto.
- Es **un solo candado global** y no un bloqueo de filas. Bloquear las filas de los ADMIN y la del autor admite bloqueos mutuos entre operaciones cruzadas, mientras que un único candado, tomado siempre primero, no los admite. Además, la administración de usuarios es poco frecuente (un ADMIN, pocos usuarios), así que serializarla no cuesta nada.
- Además de serializar las cuatro operaciones, resuelve la carrera «autor desactivado mientras opera» y los duplicados (D-7).
- Los índices únicos y las restricciones siguen ahí como red de seguridad. Un correo duplicado que llegara a la base se traduce a `EmailAlreadyRegistered`.

### Sesión y transacciones sin HTTP [P]

- `PostgresUserRepository(session)` recibe una `Session` de SQLAlchemy y no confirma nunca. `Database.new_session()` y `TransactionalRoute` (F0-03) siguen siendo los únicos que crean y cierran sesiones.
- En producción, la frontera la pondrán F0-10 (`TransactionalRoute`, que confirma con respuesta menor que 400) y F0-05 (su comando). F0-04 no añade una frontera de transacción a `app/shared/` porque nada de F0-04 la usa fuera de las pruebas.
- En las pruebas, `unit_of_work(database)` ofrece la misma semántica que `TransactionalRoute`: confirma si el bloque termina bien y revierte con una excepción.
- Las escrituras del repositorio son sentencias de SQLAlchemy Core ejecutadas con `session.execute()` (no hay objetos ORM pendientes, así que `flush()` no interviene). Las restricciones son inmediatas, no diferidas: una violación se lanza en esa misma llamada, dentro del método del repositorio y no en el `commit` de quien llama. `add` traduce **solo** la violación de `uq_app_user_email` a `EmailAlreadyRegistered`; cualquier otro fallo de la base se propaga sin traducir, para que quien llama revierta la transacción.

### Fechas [A: NFR-08, spec F0-03 §5]

`created_at` y `deactivated_at` usan `UTCDateTime` (`app/shared/types.py`): `timestamptz`, rechaza fechas sin zona y devuelve UTC. El instante lo da el `Clock` inyectado.

### Validación del correo: biblioteca y configuración [P; PL-4]

**Decisión:** no se añade ninguna biblioteca. `domain/email.py` implementa las reglas aprobadas con `re` de la biblioteca estándar (Python 3.14). Es una función pura, sin red.

**Por qué.** Se probó `email-validator` 2.4.0 (la candidata habitual, instalada solo en un directorio temporal fuera del repositorio, con Python 3.14.6 y con `check_deliverability=False`, `allow_smtputf8=False`, `allow_quoted_local=False`, `allow_domain_literal=False`) con los ejemplos de la spec:

| Regla aprobada | Resultado de la biblioteca |
|---|---|
| Dominio con al menos dos etiquetas; sin comillas ni IP entre corchetes ni `192.168.0.1` | Rechaza correctamente |
| Máximos de etiqueta (63) y de correo completo (254) | Los aplica |
| Parte local de 65 caracteres | **La acepta** salvo con `strict=True` |
| Solo ASCII (D-11, D-13) | **Acepta** `ana@españa.com` (dominio internacionalizado); haría falta comprobar ASCII por fuera |
| Normalización (D-6a) | Pasa a minúsculas solo el dominio, no la parte local |
| Cualquier dominio ASCII con dos etiquetas (spec) | **Rechaza** `.local`, `.test` e `.invalid` como nombres reservados |
| Dependencias | Añadiría `dnspython` e `idna` |

Con `strict=True` y comprobaciones previas por fuera, la biblioteca aún rechazaría dominios que la spec acepta. Cambiaría el comportamiento aprobado, y el código propio es más corto que la configuración que haría falta.

**Configuración del validador propio** (los números son los aprobados):

1. Si el texto escrito tiene algún carácter no ASCII (`isascii()` falso): `InvalidEmail`, sin transformar nada (D-13).
2. Quitar los espacios ASCII exteriores (` \t\n\r\x0b\x0c`) y pasar a minúsculas (D-6a).
3. Longitud total ≤ 254, contada en caracteres (D-6b, D-12; en ASCII coincide con bytes).
4. Exactamente una `@`; parte local de 1 a 64 caracteres, de «átomos» separados por puntos únicos, con los caracteres que RFC 5322 admite sin comillas (letras, dígitos y ``! # $ % & ' * + / = ? ^ _ ` { | } ~ -``); sin punto inicial ni final.
5. Dominio de al menos dos etiquetas separadas por punto; cada una de 1 a 63 caracteres, solo letras, dígitos y guion, sin guion inicial ni final.
6. Rechazar el dominio con forma de dirección IPv4 (cuatro etiquetas solo de dígitos) (D-11). El corchete ya no encaja en las reglas 4 y 5. Una etiqueta final numérica que no forme una IPv4 (`ana@empresa.123`) se **acepta** [A: PL-2, aceptada por el usuario].
7. Se usa `re.fullmatch` y cuantificadores sin ambigüedad (no hay retroceso catastrófico).

El nombre completo es aparte: `str.strip()` (espacios Unicode exteriores), longitud 1 a 200 en puntos de código con `len()` (D-6b, D-12).

## Cambios de persistencia y migraciones

Migración `0002_users_roles` (revisión `0002_users_roles`, `down_revision = "0001_base"`), descrita, no escrita todavía. **No depende del código de `app/`**, para que no cambie si el código cambia.

### `app_user` [A: diseño §7.2, DP-10]

| Columna | Tipo | Restricción |
|---|---|---|
| `id` | `uuid` | Clave primaria |
| `email` | `text` | `NOT NULL`, único (`uq_app_user_email`) |
| `full_name` | `text` | `NOT NULL` |
| `active` | `boolean` | `NOT NULL`, por defecto verdadero |
| `created_at` | `timestamptz` | `NOT NULL` |
| `deactivated_at` | `timestamptz` | Nulo mientras esté activo |

| Restricción | Regla | Respalda |
|---|---|---|
| `ck_app_user_email_lowercase` | `email = lower(email)` | Invariante «correo siempre normalizado» |
| `ck_app_user_email_no_whitespace` | `email !~ '\s'` | Ídem |
| `ck_app_user_full_name_not_blank` | `btrim(full_name) <> ''` | Nombre obligatorio (diseño §7.2) |
| `ck_app_user_active_deactivated_at` | `(active AND deactivated_at IS NULL) OR (NOT active AND deactivated_at IS NOT NULL)` | Invariante activo ⇔ sin fecha; criterio 21 |

[P] **No se crea `pin_hash`**: el PIN y su almacenamiento quedan fuera (spec); lo añade la migración de F0-09. **Tampoco `initials`** (diferido, diseño §7.2).

### `user_role` [A: DP-10]

| Columna | Tipo | Restricción |
|---|---|---|
| `user_id` | `uuid` | `NOT NULL`, clave foránea a `app_user(id)` (`fk_user_role_user_id`) |
| `role` | `text` | `NOT NULL`, uno de los cinco (`ck_user_role_role`) |

Clave primaria compuesta (`user_id`, `role`) (`pk_user_role`): impide repetir un rol para el mismo usuario. Sin `ON DELETE`: los usuarios no se eliminan (D-8), por lo que la clave foránea protege contra borrados accidentales.

[P] **`text` con `CHECK` y no un tipo `ENUM` de PostgreSQL**: añadir o quitar valores de un `ENUM` complica las migraciones y su reversión; los cinco roles vienen del maestro y, si cambian, será una migración explícita.

### Índices

Además de los de la clave primaria y de `uq_app_user_email` (que sirve a `find_by_email`), **no se crean índices**. El recuento de ADMIN activos recorre `user_role` por `role` y une con `app_user`; con las decenas de filas que prevé la fase no compensa uno más [P]. Se reconsidera si algún requisito futuro lo exige.

### Reversión

`downgrade` elimina `user_role` y luego `app_user`, y deja la base como `0001_base`. Las pruebas existentes de migraciones se ajustan (ver «Archivos»); el registro anterior de P0-008 y P0-009 (F0-03) no se modifica.

### Aplicación a la base de desarrollo

Este plan **no** aplica la migración a `appweb_dev` en el servidor propio. Si se quisiera, sería una operación remota que requiere su autorización previa [A: README, reglas de la base de desarrollo]. Las pruebas usan bases temporales propias.

## Interfaces o contratos necesarios

### Puerto `UserRepository` (ISP: solo lo que usan los cuatro casos de uso) [P]

| Operación | Contrato |
|---|---|
| `lock_administration()` | Serializa las operaciones de administración hasta el fin de la transacción. Es lo primero que llama el caso de uso. En memoria, no hace nada |
| `get(user_id)` | El usuario con sus roles, o nada |
| `find_by_email(email)` | Igual, por correo ya normalizado |
| `count_active_admins()` | Número de usuarios activos con `ADMIN` |
| `add(user)` | Inserta el usuario y sus roles. Un correo repetido: `EmailAlreadyRegistered` |
| `mark_deactivated(user_id, at)` | Fija `active = falso` y `deactivated_at` |
| `add_role(user_id, role)` | Inserta la asignación |
| `remove_role(user_id, role)` | Elimina la asignación |

**El puerto no tiene operación de borrado de usuarios** (criterio 9). Nada de esto confirma ni revierte.

### Puerto `AuditPort` y `AuditEvent` [P; PL-5]

`AuditPort.record(event)`: un método síncrono, sin valor de retorno.

| Campo de `AuditEvent` | Contenido |
|---|---|
| `actor_id` | Identificador del autor (nulo queda reservado al actor «sistema» de F0-05; F0-04 nunca lo usa) |
| `at` | El instante de la operación (UTC, del reloj) |
| `action` | `USER_CREATED`, `USER_DEACTIVATED`, `ROLE_ASSIGNED` o `ROLE_REMOVED` |
| `entity` | `app_user` para alta y desactivación; `user_role` para los roles (diseño §8.1) |
| `entity_id` | Identificador del usuario afectado |
| `old_value`, `new_value` | Estructuras JSON (diccionarios, listas, textos, booleanos) |
| `reason` | Texto libre opcional |

| Acción | `old_value` | `new_value` |
|---|---|---|
| `USER_CREATED` | Nulo | `{email, full_name, active: true, roles: [...]}` |
| `USER_DEACTIVATED` | `{active: true}` | `{active: false}` |
| `ROLE_ASSIGNED`, `ROLE_REMOVED` | `{roles: [antes]}` | `{roles: [después]}` |

Las listas de roles van ordenadas por nombre. Un evento por operación aplicada, nunca por una rechazada (D-5). El puerto de F0-04 **no define eventos de intentos rechazados** (DP-07, fase posterior).

**Comportamiento ante fallos.** El caso de uso invoca el puerto **después** de escribir y **antes** de que quien llama confirme. No captura ni transforma lo que el puerto lance: la excepción llega a quien llama, que revierte la transacción y con ella el cambio (diseño §7.4). Para que esto valga con el adaptador real, **F0-05 debe escribir con la misma sesión** y no confirmar por su cuenta.

**Dónde vive el puerto.** En `auth`, que es quien lo necesita [A: diseño §3.3, «propiedad del módulo que las necesita»]. El módulo `audit` de F0-05 aportará el adaptador. El backlog de F0-05 habla de «puerto y adaptador del módulo audit»; este plan lo interpreta así, y la redacción de F0-05 deberá aclararlo cuando se especifique. Si otro módulo necesita auditar, se extrae entonces una interfaz común.

### Caso de uso `UserAdministration` [P]

Constructor: repositorio, puerto de auditoría, `Clock` (de F0-03) y un generador de identificadores (por defecto `uuid4`, sustituible en pruebas). Cuatro métodos que reciben el identificador del autor y, opcionalmente, el motivo, y devuelven el usuario resultante:

| Método | Entradas |
|---|---|
| `create_user` | correo, nombre, roles (textos), motivo |
| `deactivate_user` | identificador del usuario, motivo |
| `assign_role` | identificador del usuario, rol (texto), motivo |
| `remove_role` | identificador del usuario, rol (texto), motivo |

**Motivo [A: PL-3, aceptada por el usuario]:** se recortan los espacios exteriores y un motivo vacío se trata como ausente. No hay límite de longitud en F0-04.

## Permisos y tratamiento de errores

Autorización [A: D-1]: el autor debe existir, estar activo y tener `ADMIN` en el momento de la operación, dentro del candado. Se comprueba en el caso de uso; traducirlo a 403 es de F0-10.

Todo rechazo es una excepción de dominio con tipo propio y mensaje fijo, **antes de cualquier escritura y de cualquier evento de auditoría**. Si falla después de escribir (por ejemplo, el puerto de auditoría), la excepción se propaga y la transacción de quien llama se revierte.

| Familia | Errores | Regla |
|---|---|---|
| Autorización | `NotAuthorized` | D-1, D-3 |
| Entradas inválidas | `InvalidEmail`, `InvalidFullName`, `InvalidRole`, `RolesRequired`, `RepeatedRole` | D-2, D-5, D-6a, D-6b, D-11, D-12, D-13 |
| No encontrado | `UserNotFound` | Spec «Reglas, validaciones y errores» |
| Duplicado | `EmailAlreadyRegistered` | D-7 |
| Conflicto de estado | `UserDeactivated`, `AlreadyDeactivated`, `RoleAlreadyAssigned`, `RoleNotAssigned`, `LastRole`, `LastActiveAdmin` | D-2 a D-5 |

F0-10 podrá agrupar por familia (autorización, entradas, no encontrado y conflicto) sin tocar el dominio. Los mensajes no incluyen el correo, el nombre ni el motivo.

## Pruebas o revisiones vinculadas a cada criterio de aceptación

Evidencia: **U** unitaria (sin base, con dobles), **I** integración (PostgreSQL temporal, marca `database`), **R** revisión. La numeración es la de los criterios de la spec; los casos, los del plan de pruebas (P0-129 a P0-155 son nuevos y `NO_EJECUTADA`). Los archivos son los de «Módulos y archivos».

| N.º | Verificación prevista | Casos |
|---|---|---|
| 1 | U `test_auth_user_administration` (alta con uno y dos roles); I `test_auth_users_postgres` | P0-013 |
| 2 | U `test_auth_email` (`  Ana@Empresa.com ` y `  Ana+X@Empresa.com `); U y I del alta | P0-014 |
| 3 | U alta duplicada, con otras mayúsculas, con espacios y contra un desactivado; I lo mismo contra la base | P0-014, P0-129 |
| 4 | U `test_auth_email` parametrizada con todas las formas del criterio | P0-015, P0-130 |
| 5 | U `test_auth_user_rules` y administración (`SUPERUSER`, `admin`, alta mixta); I el alta mixta no deja registros | P0-015, P0-131 |
| 6 | U nombre vacío, de solo espacios y de 201 puntos de código | P0-132, P0-130, P0-154 |
| 7 | I `test_auth_concurrency_postgres`: dos altas simultáneas con el mismo correo | P0-133 |
| 8 | U desactivar con `FixedClock`; I `timestamptz` y los campos que no cambian | P0-016 |
| 9 | U el puerto y el repositorio PostgreSQL no tienen operación de borrado (inspección); R lectura del módulo; el recuento de usuarios no baja | P0-016, P0-134 |
| 10 | U e I asignar un rol: conserva los anteriores | P0-135 |
| 11 | U e I retirar: la fila de `user_role` desaparece, el usuario permanece | P0-136 |
| 12 | U las tres operaciones sobre un identificador inexistente | P0-137 |
| 13 | U los cuatro métodos con un autor de cada rol que no es `ADMIN`, desactivado, inexistente y uno activo con `ADMIN` y otros roles | P0-138 |
| 14 | U retirar el único rol; alta sin roles | P0-139 |
| 15 | U asignar y retirar sobre un desactivado | P0-140 |
| 16 | U `ADMIN` único y dos ADMIN (secuencial); I `test_auth_concurrency_postgres`: operaciones propias y cruzadas, mixtas (desactivar frente a retirar `ADMIN`), con un doble de auditoría que retiene la primera transacción con el candado puesto; la segunda queda esperando (se comprueba en `pg_locks`) y al soltar falla o se rechaza. Control negativo en la propia prueba: con un repositorio PostgreSQL cuyo `lock_administration` no hace nada, el mismo escenario deja cero ADMIN activos, de modo que la prueba detecta la falta del candado | P0-141, P0-142 |
| 17 | U las cuatro operaciones repetidas y el rol repetido en una solicitud | P0-143 |
| 18 | U doble que registra: un evento por operación con todos sus campos, motivo opcional (desactivar sin motivo) | P0-144 |
| 19 | U una prueba por tipo de rechazo: ningún evento de cambio y el estado intacto | P0-145 |
| 20 | U la excepción del puerto llega a quien llama sin capturarse; I con `unit_of_work` y un puerto que falla: otra conexión no ve ningún cambio en las cuatro operaciones | P0-146 |
| 21 | I `test_auth_schema_postgres`: inserciones directas con correo duplicado, rol inválido, rol repetido, estado incoherente, y correo en mayúsculas | P0-147 |
| 22 | I `test_migrations_postgres` ajustada: aplicar, revertir hasta `0001_base`, reaplicar; tablas y revisión en cada paso | P0-148 |
| 23 | U ejecutar `python -m pytest -m "not database"` sin base configurada | P0-149 |
| 24 | U `test_auth_architecture`: el conjunto de rutas de la aplicación es el anterior; R sin cambios en `app/main.py` | P0-150 |
| 25 | Ejecución real en la CI del Pull Request, sin omitidas | P0-151 |
| 26 | U correos válidos con la red bloqueada | P0-152 |
| 27 | U límites 64/65, 63/64, 254/255, con espacios y mayúsculas | P0-130 |
| 28 | U `ana@localhost`, comillas, `[192.168.0.1]`, `192.168.0.1`, no ASCII | P0-153 |
| 29 | U nombre Unicode: `José Ñandú López`, 200 y 201 `ñ`; I 200 `ñ` se guarda (codificación de la base en UTF-8) | P0-154 |
| 30 | U U+00A0 antes y después, signo Kelvin, espacios ASCII exteriores | P0-155 |

**Terminación de las pruebas concurrentes y de rollback** (criterios 7, 16 y 20) [P]:
- Todas las esperas son acotadas (por ejemplo, 10 s) y fallan con un mensaje claro en vez de colgarse: la espera de que la segunda operación aparezca bloqueada en `pg_locks`, los `join` de los hilos y los eventos que sincronizan a los trabajadores.
- El doble de auditoría que retiene la primera transacción se libera en un `finally`, también si la prueba falla.
- Cada trabajador recoge su excepción y el hilo principal la comprueba y la relanza; un fallo en un hilo no pasa inadvertido.
- Antes de eliminar la base temporal se cierran las sesiones y se libera el motor (`Database.dispose`), como en las pruebas de F0-03.
- La prueba de rollback observa el estado **después de salir** de la frontera transaccional (`unit_of_work`), desde otra conexión, y comprueba además que otra operación puede tomar el candado sin esperar (`pg_try_advisory_xact_lock` devuelve verdadero), de modo que no queda ninguna transacción retenida. No basta con observar cambios aún sin confirmar.

Complementaria, sin criterio propio: `test_auth_architecture` también comprueba que el dominio, la aplicación y los puertos no importan SQLAlchemy, FastAPI, psycopg ni `app.config` [A: diseño §3.3]. Las pruebas de F0-03 que dependen de que la cabeza de migraciones sea `0001_base` se ajustan; el resto sigue igual.

## Orden de implementación y dependencias

F0-04 depende de F0-03 (`COMPLETADA`) y no de otros trabajos. Las tareas de implementación seguirán este orden:

1. **Dominio:** errores, roles, correo, usuario y nombre, con sus pruebas unitarias (criterios 2 a 6 y 26 a 30; reglas de estado).
2. **Puertos y dobles** (`ports.py`, `auth_fakes.py`).
3. **Casos de uso**, con pruebas unitarias (1 a 20 salvo la parte de integración).
4. **Migración `0002`** y ajuste de las pruebas de migraciones, incluido `downgrade` con destino (21 y 22).
5. **Tablas y repositorio PostgreSQL** con `unit_of_work` y sus pruebas de integración.
6. **Pruebas de concurrencia** y de rollback con puerto que falla.
7. **Prueba de arquitectura y de rutas** (23, 24).
8. **Validación final:** suite completa local con el túnel (`pytest -rs`, sin omitidas), `pytest -m "not database"` sin base, `git diff --check`, `build_docs.py --check` si cambió documentación, y registro de resultados en `docs/Plan_Pruebas.md` (sección 6). La CI del Pull Request (criterio 25) la ejecuta el usuario al abrirlo.

### Operaciones que requieren autorización explícita

- Cualquier acción en el servidor propio, incluida la aplicación de la migración a `appweb_dev`.
- Abrir el túnel SSH para ejecutar las pruebas con base: lo abre el usuario con su clave (README); Claude no instala ni cambia claves.
- Commit, push y Pull Request.

## Riesgos concretos y decisiones pendientes

### Decisiones aceptadas

| ID | Decisión |
|---|---|
| PL-1 | Orden de comprobación de errores: autor, entradas, destino, estado, repetición, último rol y último ADMIN. Primero el autor, para no revelar a quien no puede administrar qué entradas son válidas |
| PL-2 | Se acepta el dominio con etiqueta final numérica que no es una IP (`ana@empresa.123`), como dice la spec literal; solo se rechaza la forma de IPv4 (D-11) |
| PL-3 | El motivo se recorta, el vacío se trata como ausente y no hay límite de longitud en F0-04 |

No quedan decisiones de negocio ni de comportamiento pendientes.

### Propuestas técnicas que se aprueban con el plan

| ID | Propuesta | Alternativa descartada |
|---|---|---|
| PL-4 | Validador propio con `re`, sin dependencias (evidencia arriba) | `email-validator` con `strict=True` y comprobaciones externas |
| PL-5 | El puerto de auditoría es de `auth`; el módulo `audit` de F0-05 aporta el adaptador | Interfaz de auditoría común, hoy sin un segundo consumidor |
| PL-6 | Un candado de aviso global que serializa las cuatro operaciones | Bloqueo de filas de los ADMIN y del autor (admite bloqueos mutuos) o aislamiento `SERIALIZABLE` con reintentos (más código y reintentos que probar) |
| PL-7 | Tablas en SQLAlchemy Core, sin mapeo ORM | ORM declarativo, que acoplaría el dominio a SQLAlchemy |
| PL-8 | `role` como `text` con `CHECK`; sin `pin_hash` ni índices adicionales | Tipo `ENUM`; columna `pin_hash` anticipada |
| PL-9 | La frontera de transacción de producción no se crea en F0-04; las pruebas usan `unit_of_work` | Añadir ahora un gestor de transacciones en `app/shared/` sin uso en producción |

### Riesgos

- **Aislamiento.** El candado funciona porque la segunda operación lee tras esperar, en *READ COMMITTED* (valor por defecto). Si alguien cambiara el aislamiento por defecto, la regla se rompería en silencio; una prueba fija el supuesto.
- **Contrato con F0-05.** El adaptador real de auditoría debe usar la misma sesión, no confirmar y aceptar el evento tal como lo define F0-04. Si F0-05 necesita otro formato, se renegocia entonces.
- **Deriva entre migración y tablas de Core.** Son dos descripciones del mismo esquema. Las pruebas de integración corren sobre la base migrada y usan el repositorio, de modo que una columna distinta falla; las restricciones se prueban con SQL directo.
- **Serialización global.** Costaría solo si la administración de usuarios fuera frecuente, lo que no ocurre en esta aplicación.
- **Codificación de la base.** `char_length` y la prueba de 200 `ñ` suponen una base en UTF-8 (la de las bases temporales y las de desarrollo); P0-154 lo comprueba.
- **Correo y datos personales en los eventos.** El evento de alta lleva el correo y el nombre: es información interna y se guarda en el registro de auditoría (F0-05), solo accesible a ADMIN (FR-AUD-01 AC2).
- **Pruebas existentes de migraciones.** Se modifican (`test_migrations.py`, `test_migrations_postgres.py`); un ajuste incorrecto podría ocultar una regresión de F0-03. Se revisa en la auditoría de la implementación.
- **Sin acceso a la base de desarrollo.** Las pruebas con base necesitan el túnel (README); sin él fallan, no se omiten [A: spec F0-03 D-4].
