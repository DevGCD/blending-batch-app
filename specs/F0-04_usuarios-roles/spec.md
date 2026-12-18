# Especificación «Usuarios y roles: modelo y casos de uso» (trabajo F0-04)

## Estado

**Aprobada e implementada.** Se omite el historial de aprobaciones de esta edición pública.

- Trabajo del backlog: **F0-04** (`docs/Roadmap.md`), estado en el backlog: `PENDIENTE`.
- Depende de F0-03 (`COMPLETADA`, integrada en `main`).
- Decisiones aprobadas: **DP-10** y **DP-15** (2026-12-09) y **D-1 a D-13** (2026-12-10). Aceptación de la especificación completa: 2026-12-10. Sin decisiones pendientes.

## Objetivo

Que existan los usuarios de la aplicación y sus roles como datos persistentes, con los casos de uso para **crear** un usuario, **desactivarlo**, **asignar** un rol y **retirar** un rol, sin exponerlos por HTTP. Cada cambio se comunica a un puerto de auditoría, de modo que F0-05 conecte la auditoría real y F0-10 exponga estas operaciones a ADMIN sin rehacer las reglas.

## Referencias a requisitos del maestro

| Identificador | Cómo se relaciona con este trabajo |
|---|---|
| FR-AUTH-03 | Requisito principal: «Only ADMIN users add or deactivate users and assign roles». Aquí: alta, desactivación y asignación y retirada de roles, y quién puede hacerlas. AC1 (un desactivado no recibe enlace y sus sesiones se revocan en ≤ 1 min) **no** es de este trabajo: aquí solo queda el estado «desactivado» que F0-08 y F0-10 consultarán. AC2 (todo cambio de usuarios y roles se registra) se cubre con el puerto; el registro real es de F0-05 |
| FR-AUTH-02 | «A user can have several roles», con los cinco roles del §3. AC1 (403 de VIEWER) es de F0-10; AC2 (solo FORMULA_ADMIN modifica fórmulas) es de la Fase 1 |
| FR-AUD-01 (parcial) | Define qué debe registrarse (usuario, fecha y hora, acción, registro afectado, valor anterior, nuevo y motivo si lo hay) para los cambios de usuarios y roles. Aquí solo se define el puerto y su uso; la tabla `audit_log` y su inmutabilidad (AC1) son de F0-05 |
| §3 (Stakeholders, usuarios y roles) | Fuente de los cinco roles: `ADMIN`, `SUPERVISOR`, `FORMULA_ADMIN`, `RELEASE_APPROVER`, `VIEWER`. El Supervisor de Blending tiene `SUPERVISOR` y `ADMIN` |
| NFR-08 (parcial) | Toda marca de tiempo (`created_at`, `deactivated_at`) se guarda en UTC |
| NFR-11 (parcial) | La CI ejecuta las pruebas de este trabajo en cada commit |

Decisiones y diseño aplicables (no son requisitos del maestro): DP-10 y DP-15 (resueltas el 2026-12-09); diseño §3.2, §3.3 y §3.4 (módulo `auth`, capas y puertos), §6.1 y §6.4 (roles y permisos), §7.1, §7.2 y §7.4 (convenciones, `app_user`, `user_role`, misma transacción) y §8.1 (acciones que se registran); backlog F0-04 (alcance y criterios 1 a 4 de su ficha) y F0-05 y F0-10 (trabajos vecinos).

Casos del plan de pruebas: P0-013 a P0-016 (`docs/Plan_Pruebas.md`, §4.3). Los demás criterios tienen casos nuevos, P0-129 a P0-155, ya registrados en el plan de pruebas como `NO_EJECUTADA` (observación O-2). P0-017 y P0-018 son de F0-05.

## Alcance y exclusiones

### Estado actual (comprobado en el repositorio)

| Elemento | Hoy |
|---|---|
| Módulo `auth` (`app/modules/`) | No existe |
| Tablas de negocio | No existen; `migrations/versions/0001_base.py` no cambia el esquema |
| Acceso a datos | Existen la sesión y la transacción por petición, el reloj, el tipo de fecha en UTC y las bases temporales de pruebas (`app/shared/`, `tests/support/`; F0-03) |
| Rutas HTTP | Solo `GET /health` |

### Incluido

1. Crear un usuario con correo, nombre completo y uno o varios roles.
2. Desactivar un usuario, sin borrarlo.
3. Asignar un rol a un usuario y retirárselo.
4. Correo normalizado y único.
5. Almacenamiento en PostgreSQL de usuarios y roles, con su migración.
6. Un puerto de auditoría que los casos de uso invocan en cada cambio; en las pruebas unitarias lo implementa un doble de prueba.
7. Pruebas unitarias (sin base de datos) y de integración (PostgreSQL temporal).

### Excluido

- HTTP: rutas, respuestas 401 y 403, CSRF y pantallas (F0-10, F0-12).
- Tokens de enlace, sesiones y su revocación (F0-08); PIN (F0-09).
- Auditoría real: tabla `audit_log`, adaptador, permisos de base de datos y transacción compartida con ella (F0-05); consulta y exportación (F0-11).
- Alta inicial del primer ADMIN y actor «sistema» (F0-05, DP-08; decisión D-1).
- **Reactivación de un usuario y edición de nombre o correo (DP-15: fuera del alcance actual).**
- Borrado físico de usuarios.
- Consulta y listado de usuarios más allá de lo que necesiten las reglas y pruebas de este trabajo: la búsqueda por correo es de F0-08 y el listado de F0-10 (D-9).
- Envío de correos, `initials` y firma (Fase 2).

## Actores y permisos

| Actor | Puede | No puede |
|---|---|---|
| Usuario activo con rol `ADMIN` | Crear usuarios, desactivarlos, asignar roles y retirarlos (FR-AUTH-03) | Reactivar ni editar nombre o correo (DP-15) |
| Usuario activo sin rol `ADMIN` (`SUPERVISOR`, `FORMULA_ADMIN`, `RELEASE_APPROVER`, `VIEWER`, solas o combinadas) | Nada de lo anterior (FR-AUTH-03; diseño §6.4) | Crear, desactivar, asignar ni retirar roles |
| Usuario desactivado o inexistente | Nada | Actuar como autor de ninguna operación |

La regla «solo ADMIN» es del maestro. **Decisión D-1:** los casos de uso reciben el autor y comprueban, en el momento de la operación, que existe, está activo y tiene `ADMIN`; F0-10 traducirá el rechazo a 403. El actor «sistema» del alta inicial lo añade F0-05, no este trabajo.

## Comportamiento esperado

Cada operación recibe un **autor** (el usuario que la ejecuta) y, opcionalmente, un **motivo** en texto libre (opcional en las cuatro operaciones y recomendado al desactivar: D-10; diseño §8.1). Una desactivación sin motivo se aplica. Todas son atómicas: o se aplican por completo o no cambia nada.

### 1. Crear un usuario
- Datos: correo, nombre completo y uno o varios roles de los cinco.
- El correo se **normaliza** (ver «Normalización y sintaxis del correo»): `  Ana@Empresa.com ` se guarda como `ana@empresa.com`.
- El usuario queda **activo**, con sus roles, la fecha de creación y sin fecha de desactivación.
- Un correo ya registrado (aunque se escriba con otras mayúsculas o con espacios laterales) se rechaza.
- Se informa al puerto de auditoría de «usuario creado», con valor anterior vacío y como valor nuevo los datos del usuario (correo normalizado, nombre, estado y roles).

### 2. Desactivar un usuario
- El usuario pasa a **inactivo** y se fija su fecha de desactivación (UTC). Nada se borra: el registro conserva correo, nombre, roles y fecha de creación.
- Se informa al puerto de «usuario desactivado», con estado anterior `activo = verdadero` y nuevo `falso`, y el motivo si se dio.

### 3. Asignar un rol
- El usuario conserva los roles que tenía y añade el indicado.
- Se informa al puerto de «rol asignado», con la lista de roles antes y después.

### 4. Retirar un rol
- El usuario deja de tener el rol indicado y conserva los demás. La asignación se elimina; el usuario no (D-8).
- Se informa al puerto de «rol retirado», con la lista de roles antes y después.

### 5. Auditoría
- Una operación que se aplica genera **una** entrada, con autor, fecha y hora, acción, entidad, identificador del registro, valor anterior, valor nuevo y motivo (si lo hay).
- Una operación rechazada no entrega al puerto ningún evento de cambio y no cambia nada (D-5). Esto no impide que una fase posterior registre intentos rechazados como eventos de seguridad (DP-07).
- F0-04 entrega los eventos al puerto, incluido el de rol retirado; su persistencia la implementa F0-05 (D-8).
- Si el puerto de auditoría falla, la operación falla y no queda ningún cambio (diseño §7.4: el cambio y su entrada se confirman juntos). F0-05 repite esta comprobación con el adaptador real.

### 6. Invariantes de los datos
- Un usuario está activo si y solo si no tiene fecha de desactivación.
- El correo es único y está siempre normalizado.
- Los roles son solo los cinco definidos y un usuario no tiene el mismo rol dos veces (DP-10).

## Reglas, validaciones y errores

Cada rechazo es un error **identificable por su tipo** (F0-10 lo traducirá a respuestas HTTP) y deja la base y la auditoría sin cambios.

| Situación | Resultado | Origen |
|---|---|---|
| Correo vacío o con sintaxis no válida | Rechazo (ver «Normalización y sintaxis del correo») | Backlog F0-04 criterio 2; P0-015 |
| Correo ya registrado, incluso con otras mayúsculas o con espacios laterales, y aunque el registrado esté desactivado (decisión D-7) | Rechazo | Backlog criterio 2; P0-014; diseño §7.2; decisión D-7 |
| Nombre vacío (solo espacios incluido) | Rechazo | Diseño §7.2 (`full_name` obligatorio) |
| Rol fuera de los cinco, o escrito de otro modo que en mayúsculas exactas, decisión D-6a (en alta, asignación o retirada) | Rechazo; en el alta no se crea nada, aunque otros roles sean válidos | Backlog criterio 4; P0-015 |
| Alta sin ningún rol | Rechazo | Decisión D-2 |
| Usuario inexistente en desactivar, asignar o retirar | Rechazo | Consecuencia de las reglas anteriores |
| El autor no es un usuario activo con rol `ADMIN` | Rechazo | FR-AUTH-03; decisión D-1 |
| Retirar el último rol de un usuario | Rechazo | Decisión D-2 |
| Asignar o retirar un rol a un usuario desactivado | Rechazo | Decisión D-3 |
| Desactivar o retirar `ADMIN` al último ADMIN activo | Rechazo | Decisión D-4 |
| Desactivar a un desactivado; asignar un rol ya asignado; retirar uno que no tiene; roles repetidos en una misma solicitud | Rechazo, sin evento de cambio | Decisión D-5 |
| Fallo del puerto de auditoría | La operación falla y no queda ningún cambio | Diseño §7.4 |
| Dos altas simultáneas con el mismo correo | Se crea una y la otra se rechaza como duplicada | Diseño §7.2 (único) |

### Normalización y sintaxis del correo (D-6a, D-6b, D-11, D-12)

**Comprobación previa de ASCII (D-13).** Se hace sobre el texto tal como se escribió: si contiene **cualquier carácter no ASCII**, el correo se rechaza, también cuando estuviera en los extremos (por ejemplo, un espacio no separable) o cuando una transformación Unicode lo volviera ASCII (por ejemplo, el signo Kelvin `K` pasaría a `k`). Ningún carácter no ASCII se descarta ni se transforma.

**Normalización**, en este orden, después de esa comprobación y antes de validar, medir y comparar:
1. Se quitan los espacios ASCII al inicio y al final.
2. Toda la dirección (parte local y dominio) se pasa a minúsculas.

No se hace nada más: no se quitan espacios interiores (provocan rechazo), ni puntos, ni la parte tras `+`. `ana+x@empresa.com` y `ana@empresa.com` son correos distintos. La unicidad se compara sobre el resultado normalizado.

**Sintaxis (D-6a y D-11).** Tras normalizar, el correo debe cumplir todo lo siguiente:
- Solo caracteres **ASCII** (comprobación previa de D-13).
- Una sola `@`.
- **Parte local:** de 1 a **64** caracteres, formada por los caracteres que el estándar de direcciones de correo (RFC 5322) admite sin comillas, como letras, dígitos, `_`, `+` y `-`, separados por puntos únicos, sin punto inicial ni final. **No se admite** una parte local entre comillas.
- **Dominio:** al menos **dos etiquetas** separadas por puntos (se rechaza el dominio de una sola etiqueta, como `localhost`); cada etiqueta de 1 a **63** caracteres, solo con letras, dígitos y guion, y sin guion inicial ni final. **No se admite** un dominio expresado como dirección IP, ni entre corchetes (`[192.168.0.1]`) ni como cuatro números separados por puntos (`192.168.0.1`).
- **Correo completo:** como máximo **254** caracteres, medidos tras normalizar (D-6b).
- No se comprueba que el buzón exista ni se restringe el dominio a uno empresarial. La biblioteca o el método que lo implemente se decide en el plan.

**Longitudes (D-12).** Todas se miden después de la normalización acordada y se cuentan en **puntos de código Unicode**, no en bytes ni en caracteres visibles. En el correo, que solo admite ASCII, caracteres y bytes coinciden.

**Otras entradas.**
- **Nombre completo:** obligatorio (diseño §7.2); sin espacios exteriores (D-6a); entre **1 y 200** puntos de código tras quitarlos (D-6b, D-12). **Admite Unicode**, incluidas las tildes.
- **Roles (D-6a):** exactamente `ADMIN`, `SUPERVISOR`, `FORMULA_ADMIN`, `RELEASE_APPROVER` o `VIEWER`, en mayúsculas.

## Criterios de aceptación

Evidencia: **Unitaria** = sin base de datos, con repositorio y auditoría de doble de prueba; **Integración** = contra PostgreSQL temporal (marca `database`); **Revisión** = lectura del código o del repositorio; **Actions** = ejecución real en GitHub. **Origen:** «Maestro», «Diseño» y «Backlog» son requisito existente; «Decisión D-n» es una regla que no figura en los documentos y que el usuario confirmó (2026-12-10), con sus precisiones.

| N.º | Criterio | Origen | Evidencia | Caso |
|---|---|---|---|---|
| 1 | Se crea un usuario con un rol y otro con dos roles: ambos quedan activos, sin fecha de desactivación y con exactamente los roles dados | Backlog crit. 1; FR-AUTH-02; FR-AUTH-03 | Unitaria, Integración | P0-013 |
| 2 | El correo `  Ana@Empresa.com ` se guarda como `ana@empresa.com`; la normalización solo quita espacios laterales y pasa a minúsculas (`  Ana+X@Empresa.com ` queda `ana+x@empresa.com`) | Diseño §7.1; P0-014 | Unitaria, Integración | P0-014 |
| 3 | Crear un segundo usuario con `ANA@empresa.com` o con espacios laterales se rechaza, el primero no cambia y no se crea ningún registro; el resultado es el mismo si el primero está desactivado (D-7) | Backlog crit. 2; FR-AUTH-03 | Unitaria, Integración | P0-014, P0-129 |
| 4 | Se rechazan, y no se crea ningún registro, los correos: vacío o solo con espacios; sin `@`; con más de una `@`; sin parte local o sin dominio; con espacio interior; con punto inicial, final o repetido en la parte local; con etiqueta de dominio vacía, o que empieza o termina con guion; con nombre visible (`Ana López <ana@empresa.com>`); y con dos direcciones (D-6a) | Backlog crit. 2; decisión D-6a | Unitaria | P0-015, P0-130 |
| 5 | Un rol fuera de los cinco (por ejemplo `SUPERUSER`; `admin` en minúsculas, decisión D-6a) se rechaza en el alta, la asignación y la retirada; un alta con un rol válido y otro inválido no crea nada | Backlog crit. 4 | Unitaria, Integración | P0-015, P0-131 |
| 6 | Un nombre vacío o solo con espacios se rechaza y no se crea ningún registro (diseño §7.2); uno de más de 200 puntos de código, medidos tras quitar los espacios exteriores, también (D-6b, D-12) | Diseño §7.2; decisión D-6b | Unitaria | P0-132, P0-130, P0-154 |
| 7 | Dos altas simultáneas con el mismo correo, desde dos conexiones, dejan un solo usuario y una de ellas se rechaza como duplicada | Diseño §7.2 | Integración | P0-133 |
| 8 | Tras desactivar, el usuario sigue existiendo con `activo = falso` y fecha de desactivación igual al instante del reloj de la aplicación, guardada como `timestamptz`; correo, nombre, roles y fecha de creación no cambian | Backlog crit. 3; FR-AUTH-03; NFR-08 | Unitaria, Integración | P0-016 |
| 9 | Ningún caso de uso ni método del repositorio elimina un usuario; tras cualquier operación el número de usuarios no disminuye | Backlog alcance; diseño §7.1 | Unitaria, Revisión | P0-016, P0-134 |
| 10 | Asignar un rol añade el indicado y conserva los que tenía | FR-AUTH-03; FR-AUTH-02 | Unitaria, Integración | P0-135 |
| 11 | Retirar un rol quita el indicado y conserva los demás; elimina la asignación de ese rol y no el usuario (D-8) | FR-AUTH-03; decisión D-8 | Unitaria, Integración | P0-136 |
| 12 | Desactivar, asignar o retirar sobre un usuario inexistente se rechaza y no cambia nada | Consecuencia de las reglas anteriores | Unitaria | P0-137 |
| 13 | Con un autor de cada uno de los otros cuatro roles, de un usuario desactivado y de un usuario inexistente, las cuatro operaciones se rechazan sin cambios ni entrada de auditoría; con un autor activo con `ADMIN`, entre otros roles, se aplican (D-1) | FR-AUTH-03; diseño §6.4; decisión D-1 | Unitaria | P0-138 |
| 14 | Retirar el único rol de un usuario se rechaza, y un alta sin roles se rechaza (D-2) | Decisión D-2 | Unitaria | P0-139 |
| 15 | Asignar o retirar un rol a un usuario desactivado se rechaza (D-3) | Decisión D-3 | Unitaria | P0-140 |
| 16 | Con un solo ADMIN activo, desactivarlo o retirarle `ADMIN` se rechaza; con dos, se permite para uno de ellos. Con dos ADMIN activos y desde dos conexiones a la vez, ni dos desactivaciones cruzadas, ni dos retiradas de `ADMIN` cruzadas, ni una desactivación y una retirada de `ADMIN` sobre el otro dejan cero ADMIN activos (D-4) | Decisión D-4 | Unitaria, Integración | P0-141, P0-142 |
| 17 | Desactivar a un desactivado, asignar un rol ya asignado, retirar uno no asignado y repetir un rol en la misma solicitud se rechazan sin cambios ni evento de cambio (D-5) | Decisión D-5 | Unitaria | P0-143 |
| 18 | Cada operación aplicada invoca el puerto de auditoría **una sola vez** con autor, fecha y hora (UTC, del reloj de la aplicación), acción, entidad, identificador, valor anterior, valor nuevo y motivo, con los valores de «Comportamiento esperado» (alta: vacío → datos del usuario; desactivar: `activo` verdadero → falso; roles: lista antes → después). El motivo es opcional: una desactivación sin motivo se aplica y su evento lleva el motivo vacío (D-10) | FR-AUTH-03 AC2; FR-AUD-01; diseño §8.1 | Unitaria | P0-144 (y P0-057 a P0-059 con el adaptador real, F0-05) |
| 19 | Una operación rechazada por cualquier regla no entrega al puerto de auditoría ningún evento de cambio ni cambia el estado (D-5) | FR-AUD-01; diseño §7.4; decisión D-5 | Unitaria | P0-145 |
| 20 | Si el puerto de auditoría falla, la operación falla y, desde otra conexión, no se ve ningún cambio | Diseño §7.4; backlog F0-05 crit. 2 | Unitaria, Integración | P0-146 |
| 21 | La base de datos rechaza por sí misma, sin pasar por los casos de uso, un correo duplicado, un rol fuera de los cinco, un rol repetido para el mismo usuario y una combinación de `activo` y fecha de desactivación contraria a la invariante | Diseño §7.2; DP-10 | Integración | P0-147 |
| 22 | Sobre una base vacía, aplicar la migración, revertirla y volver a aplicarla termina sin errores; al revertir desaparecen las tablas de este trabajo y queda el estado de `0001_base`. Las pruebas de migraciones de F0-03 se ajustan a que `head` ya tiene tablas de negocio | Backlog entregables; spec F0-03 crit. 6 | Integración | P0-148 (ajuste de P0-008 y P0-009) |
| 23 | Las pruebas unitarias de este trabajo pasan sin configurar ninguna base de datos (`pytest -m "not database"`) | Backlog F0-04 alcance | Unitaria | P0-149 |
| 24 | No se añade ninguna ruta HTTP: las rutas de la aplicación siguen siendo las de antes y las pruebas anteriores pasan | Backlog exclusiones | Revisión, Unitaria | P0-150 |
| 25 | La suite completa, con las pruebas `database`, pasa en la CI de GitHub sobre el Pull Request, sin omitir ninguna | NFR-11 | Actions | P0-151 |
| 26 | Se aceptan y guardan normalizados `ana@empresa.com`, `  Ana.Lopez+Blending@Sub.Empresa.com ` (como `ana.lopez+blending@sub.empresa.com`) y `ana@otra-empresa.org`; la validación no hace consultas de red ni restringe el dominio (D-6a) | Decisión D-6a | Unitaria | P0-152 |
| 27 | Los límites del correo se cumplen en el valor y por encima de él, medidos tras normalizar: una parte local de 64 caracteres se acepta y una de 65 se rechaza; una etiqueta de dominio de 63 se acepta y una de 64 se rechaza; un correo completo de 254 se acepta (también con espacios exteriores y mayúsculas, que no cuentan) y uno de 255 se rechaza (D-6b, D-11) | Decisiones D-6b y D-11 | Unitaria | P0-130 |
| 28 | Se rechazan, y no se crea ningún registro: un dominio de una sola etiqueta (`ana@localhost`), una parte local entre comillas (`"ana lopez"@empresa.com`), un dominio como dirección IP (`ana@[192.168.0.1]` y `ana@192.168.0.1`) y un correo con cualquier carácter no ASCII (`análisis@empresa.com`, `ana@empresa.mx` con una letra no ASCII en el dominio) (D-11) | Decisión D-11 | Unitaria | P0-153 |
| 29 | El nombre admite Unicode: «José Ñandú López» se acepta; un nombre de 200 puntos de código se acepta aunque ocupe más de 200 bytes en UTF-8 (200 veces `ñ`) y uno de 201 se rechaza; los espacios exteriores no cuentan (D-12) | Decisiones D-6b y D-12 | Unitaria | P0-154 |
| 30 | Un correo con un carácter no ASCII se rechaza aunque el carácter esté en un extremo (espacio no separable U+00A0, antes o después) o aunque pasar a minúsculas lo convirtiera en ASCII (signo Kelvin U+212A); no se crea ningún registro y los espacios ASCII exteriores siguen quitándose (D-13) | Decisión D-13 | Unitaria | P0-155 |

## Ejemplos relevantes

Los ejemplos ilustran los criterios; no añaden requisitos.

**Normales (criterios 1, 2, 8, 10, 11 y 18).**

| Operación | Entrada | Resultado |
|---|---|---|
| Crear | Autor ADMIN; `  Ana@Empresa.com `, «Ana López», `SUPERVISOR` y `ADMIN` | `ana@empresa.com`, activo, dos roles. Auditoría: alta, vacío → `{correo, nombre, activo: verdadero, roles}` |
| Asignar | `ana@empresa.com` recibe `FORMULA_ADMIN` | Roles: `ADMIN, SUPERVISOR` → `ADMIN, FORMULA_ADMIN, SUPERVISOR` |
| Retirar | A ese usuario se le retira `SUPERVISOR` | `ADMIN, FORMULA_ADMIN, SUPERVISOR` → `ADMIN, FORMULA_ADMIN` |
| Desactivar | Otro usuario activo, 2026-12-09 15:30 UTC | `activo`: verdadero → falso; fecha de desactivación 2026-12-09 15:30 UTC (09:30 en America/Chicago); el registro y sus roles siguen |

**Límites (criterios 3, 7, 16 y 17).**

| Caso | Resultado |
|---|---|
| `ANA@EMPRESA.COM` cuando ya existe `ana@empresa.com` | Rechazo por duplicado; no se crea nada |
| Dos solicitudes simultáneas para `nuevo@empresa.com` | Un usuario creado; la otra, rechazada |
| Hay dos ADMIN activos y cada uno intenta desactivar al otro a la vez | Como máximo uno se desactiva; nunca quedan cero |
| Retirar un rol que el usuario no tiene | Rechazo y ninguna entrada de auditoría |

**Sintaxis del correo (criterios 2, 4, 26 y 28).** Resultado tras normalizar.

| Correo escrito | Resultado |
|---|---|
| `ana@empresa.com` | Aceptado: `ana@empresa.com` |
| `  Ana.Lopez+Blending@Sub.Empresa.com ` | Aceptado: `ana.lopez+blending@sub.empresa.com` |
| `ana@otra-empresa.org` | Aceptado (no se restringe el dominio) |
| `ana`, `ana@`, `@empresa.com`, `ana@@empresa.com`, `ana@x@empresa.com` | Rechazado: falta `@`, parte local o dominio, o sobra una `@` |
| `ana empresa@x.com` | Rechazado: espacio interior |
| `.ana@empresa.com`, `ana.@empresa.com`, `ana..lopez@empresa.com` | Rechazado: punto inicial, final o repetido en la parte local |
| `ana@empresa..com`, `ana@empresa.com.`, `ana@-empresa.com`, `ana@empresa-.com` | Rechazado: etiqueta de dominio vacía o con guion en un extremo |
| `Ana López <ana@empresa.com>`, `ana@empresa.com, luis@empresa.com` | Rechazado: nombre visible o dos direcciones |
| `ana@localhost` | Rechazado: dominio de una sola etiqueta (D-11) |
| `"ana lopez"@empresa.com` | Rechazado: parte local entre comillas (D-11) |
| `ana@[192.168.0.1]`, `ana@192.168.0.1` | Rechazado: dominio como dirección IP (D-11) |
| `análisis@empresa.com` | Rechazado: carácter no ASCII (D-11) |
| `ana@empresa.com` precedido de un espacio no separable (U+00A0) | Rechazado: carácter no ASCII, aunque esté en el extremo (D-13) |
| `ana@empresa.com` con la `k` de la parte local escrita como signo Kelvin (U+212A) | Rechazado: carácter no ASCII, aunque minúsculas lo volviera `k` (D-13) |

**Límites de longitud (criterios 27 y 29).** Las longitudes se indican en caracteres.

| Caso | Resultado |
|---|---|
| Parte local de 64 letras `a` con dominio `empresa.com`; con 65 letras | Aceptado; rechazado |
| Dominio con una etiqueta de 63 letras seguida de `.com`; con una de 64 | Aceptado; rechazado |
| Correo de 254 caracteres: parte local de 64 letras, `@` y dominio de etiquetas de 63, 63 y 61 letras separadas por puntos; con la última de 62 (255) | Aceptado; rechazado |
| El mismo correo de 254 escrito en mayúsculas y con espacios exteriores | Aceptado; se guarda en minúsculas y sin espacios |
| Nombre de 200 veces `ñ` (400 bytes UTF-8); de 201 | Aceptado; rechazado |
| Nombre `  José Ñandú López  ` | Aceptado como `José Ñandú López` |

**Errores (criterios 4, 5, 6, 13 y 20).**

| Caso | Resultado |
|---|---|
| Correo `ana@` o `ana empresa@x.com` | Rechazo por sintaxis |
| Roles `ADMIN` y `SUPERUSER` en un alta | Rechazo; el usuario no se crea ni con `ADMIN` |
| Un usuario con solo `VIEWER` intenta crear a otro | Rechazo; ni cambio ni auditoría |
| El puerto de auditoría lanza un error al desactivar | La operación falla; el usuario sigue activo |

## Dudas y decisiones pendientes

### Aprobadas

| ID | Decisión | Criterios y casos |
|---|---|---|
| DP-10 | Roles en la tabla `user_role`, clave compuesta `user_id` + `role`; un usuario puede tener varios de los cinco roles | 1, 5, 10, 11, 21 |
| DP-15 | Reactivación y edición de nombre o correo, fuera del alcance actual de F0-04 (F0-10 no cambia) | «Alcance y exclusiones» |
| D-1 | Cada operación recibe un autor y se rechaza si no existe, está desactivado o no tiene `ADMIN`. F0-10 lo traducirá a 403; el actor «sistema» lo añade F0-05 | 13; P0-138 |
| D-2 | Un usuario siempre tiene al menos un rol: el alta sin roles y retirar el último se rechazan | 14; P0-139 |
| D-3 | Un usuario desactivado es un registro congelado: no se le asignan ni retiran roles, ni actúa como autor | 13, 15; P0-138, P0-140 |
| D-4 | Se rechaza desactivar o retirar `ADMIN` si dejaría cero ADMIN activos, también si lo hace el propio ADMIN y con operaciones simultáneas | 16; P0-141, P0-142 |
| D-5 | Desactivar a un desactivado, asignar un rol ya asignado, retirar uno no asignado y repetir un rol en la solicitud son errores, sin cambios y sin evento de cambio exitoso. No se prohíbe registrar intentos rechazados como eventos de seguridad en una fase posterior | 17, 19; P0-143, P0-145 |
| D-6a | Sintaxis del correo validada (no solo comprobaciones mínimas), sin comprobar el buzón ni restringir el dominio; normalización y ejemplos definidos arriba; roles exactos en mayúsculas; nombre sin espacios laterales | 2, 4, 5, 26; P0-015, P0-131, P0-152 |
| D-6b | Correo hasta 254 caracteres y nombre de 1 a 200, medidos tras la normalización | 6, 27, 29; P0-130, P0-154 |
| D-7 | El correo de un desactivado sigue ocupado: un alta con él se rechaza como duplicado. Volver a registrar a la persona exigiría reabrir DP-15 | 3; P0-129 |
| D-8 | Retirar un rol elimina la asignación de `user_role`; los usuarios no se eliminan. F0-04 entrega el evento al puerto de auditoría y F0-05 implementa su persistencia | 11, 18; P0-136, P0-144 |
| D-9 | F0-04 incluye solo las lecturas que necesitan sus reglas y pruebas; la búsqueda por correo es de F0-08 y el listado de F0-10 | «Alcance y exclusiones» |
| D-10 | Motivo opcional en las cuatro operaciones, recomendado al desactivar (no obligatorio) | 18; P0-144 |
| D-11 | Se rechazan dominios de una sola etiqueta, partes locales entre comillas y dominios como direcciones IP. Solo se admite ASCII en el correo. Máximos: 64 la parte local, 63 cada etiqueta del dominio y 254 el correo completo. Complementa la validación sintáctica | 27, 28; P0-130, P0-153 |
| D-12 | Longitudes medidas tras la normalización y en puntos de código Unicode, no en bytes ni caracteres visibles. El nombre admite Unicode, incluidas tildes, de 1 a 200 tras retirar espacios exteriores | 6, 29; P0-130, P0-154 |
| D-13 | La comprobación de ASCII se hace sobre el texto escrito, antes de normalizar: cualquier carácter no ASCII rechaza el correo, salvo que solo se quiten espacios ASCII en los extremos | 30; P0-155 |

### Pendientes de decisión del mantenedor

Ninguna.

### Observaciones

| ID | Tema |
|---|---|
| O-1 | El diagrama ER del maestro (`docs/diagrams/09b_er_batches.mmd`, entidad `USER`) todavía tiene la cadena `roles`; DP-10 la sustituye por la tabla. No lo he modificado: el maestro es documento de requisitos y generado. Si quiere alinearlo, habría que editar el `.mmd`, anotar una versión nueva en `docs/_src/master_en.md` y ejecutar `scripts/build_docs.py`. El diseño §7.2 ya explica la diferencia |
| O-2 | Los casos de esta especificación están registrados: P0-013 a P0-016, que ya existían, y los nuevos P0-129 a P0-155, añadidos el 2026-12-10 en el plan de pruebas (§4.3). Los nuevos están `NO_EJECUTADA` y sin resultados. Todas las decisiones tienen caso |
| O-3 | `tests/integration/test_migrations_postgres.py` comprueba que, tras aplicar `head`, solo existe `alembic_version`. Con este trabajo dejará de ser cierto; el criterio 22 incluye ajustar esas pruebas |
| O-4 | F0-10 dice «asignar roles» y no menciona retirarlos (P0-059 sí prueba «asignar y retirar»). No lo he tocado para no ampliar F0-10; se aclarará cuando se especifique |
| O-5 | FR-AUTH-03 AC1 (sin enlace y sesiones revocadas en ≤ 1 min) y FR-AUTH-02 AC1 no se cierran aquí: este trabajo solo deja los datos que F0-08 y F0-10 usarán |
