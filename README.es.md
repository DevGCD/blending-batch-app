# Blending Batch App

> Aplicación web para digitalizar los registros de lotes de blending de una destilería: fórmulas, adiciones, mediciones, firmas, liberación y bitácora de auditoría.

🇬🇧 [Read in English](README.md)

## Problema

Los registros de lotes de blending se llevan en papel y hojas de cálculo: las fórmulas se copian a mano, las mediciones se transcriben desde la pantalla de los instrumentos y las aprobaciones se firman en formatos impresos. Es lento, propenso a errores y difícil de rastrear.

Este proyecto lo sustituye por una única aplicación web (adaptada a móvil) que calcula las fórmulas, guía al operador en las mediciones, guarda cada registro con trazabilidad completa y genera los documentos necesarios para la liberación.

## Alcance y estado

El alcance completo está en [`docs/Master_Document.md`](docs/Master_Document.md) (requisitos, diagramas de proceso y criterios de aceptación; en inglés). El desarrollo se divide en fases (ver [`docs/Roadmap.md`](docs/Roadmap.md)).

**Estado actual: Fase 0 (fundamentos).**

| Área | Estado |
|---|---|
| Configuración del proyecto y marco de pruebas | Hecho |
| Acceso a datos: SQLAlchemy, migraciones con Alembic, transacciones por petición, marcas de tiempo en UTC | Hecho |
| Integración continua con PostgreSQL efímero | Hecho |
| Usuarios y roles: modelo de dominio, casos de uso y persistencia en PostgreSQL | Hecho a nivel de dominio y persistencia; aún sin API HTTP |
| Auditoría base, acceso sin contraseña, API de permisos, frontend | Planeado |
| Catálogo de fórmulas, flujo de lotes, reportes | Planeado (fases 1 a 3) |

El único endpoint HTTP actual es `GET /health`.

## Stack

- **Python 3.14**, **FastAPI**, **Uvicorn**
- **PostgreSQL 18**, **SQLAlchemy 2**, **Alembic** (migraciones), **psycopg 3**
- **pytest**: 931 pruebas (771 sin base de datos, 160 necesitan PostgreSQL), **pytest-cov**
- **GitHub Actions** con un servicio PostgreSQL efímero en cada ejecución
- **Docker Compose** para la base de datos de desarrollo

## Arquitectura

El código sigue un estilo modular y hexagonal: las reglas de dominio no dependen de frameworks y todo lo externo (base de datos, correo, almacenamiento de archivos) queda detrás de un puerto con un adaptador intercambiable.

```mermaid
flowchart LR
    Client[Navegador / móvil] --> API[FastAPI]
    API --> App[Capa de aplicación<br/>casos de uso]
    App --> Domain[Dominio<br/>entidades y reglas]
    App --> Ports[Puertos]
    Ports --> PG[Adaptador PostgreSQL<br/>SQLAlchemy]
    Ports -.planeado.-> Mail[Adaptador de correo]
    Ports -.planeado.-> Storage[Adaptador de almacenamiento]
    PG --> DB[(PostgreSQL)]
    Alembic[Migraciones Alembic] --> DB
```

Hay más diagramas (proceso, secuencias, ER, despliegue) en [`docs/diagrams/`](docs/diagrams/).

## Ejecución local

Requisitos: Python 3.14 y Git.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env               # Windows: Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Después abra http://127.0.0.1:8000/health o la documentación de la API en http://127.0.0.1:8000/docs.

La configuración se lee de variables de entorno (y de `.env` fuera de producción). Ver [`.env.example`](.env.example). `SECRET_KEY` y `DATABASE_URL` son obligatorias con `APP_ENV=production`.

## Ejecución de las pruebas

```bash
python -m pytest -m "not database"    # sin base de datos (771 pruebas)
```

Las pruebas `database` crean y eliminan bases temporales, por lo que necesitan un servidor PostgreSQL y un rol con permiso para crear bases (`TEST_DATABASE_URL`). En [`deploy/dev-db/`](deploy/dev-db/) hay una instancia de desarrollo lista para usar:

```bash
cd deploy/dev-db
mkdir secrets                      # ignorado por Git
# escriba una clave en cada archivo: secrets/admin_password, secrets/dev_password, secrets/test_password
docker compose up -d
```

Escucha solo en `127.0.0.1:15432`. Defina `TEST_DATABASE_URL` como `postgresql+psycopg://appweb_test:<test_password>@127.0.0.1:15432/postgres` y ejecute la suite completa con `python -m pytest -rs`. Sin base de datos esas pruebas fallan; no se omiten.

Durante el desarrollo se usa una base de datos con **datos exclusivamente ficticios**; este repositorio no contiene datos de producción ni las pruebas los usan.

## Estructura del repositorio

```
app/            Código de la aplicación (configuración, infraestructura compartida, módulos)
  modules/auth/   Usuarios y roles: dominio, aplicación, puertos, adaptador PostgreSQL
  shared/         Base de datos, transacciones, reloj, zonas horarias
migrations/     Migraciones de Alembic
tests/          Pruebas unitarias y de integración
docs/           Requisitos (Documento Maestro), diseño, plan de pruebas, roadmap, diagramas
specs/          Especificación y plan técnico de cada trabajo de la Fase 0
deploy/dev-db/  PostgreSQL de desarrollo (Docker Compose)
scripts/        build_docs.py: genera docs/Master_Document.md desde sus fuentes
.github/        Flujo de CI
```

`docs/Master_Document.md` es un archivo generado: edite `docs/_src/master_en.md` y `docs/diagrams/*.mmd` y ejecute `python scripts/build_docs.py` (`--check` verifica que esté actualizado).

## Proceso de desarrollo

El proyecto se construye primero con especificación (*spec-first*), con asistentes de IA que trabajan bajo roles explícitos:

1. Se redacta una **especificación** por trabajo, con criterios de aceptación y dudas abiertas.
2. Siguen un **plan técnico** y una **lista de tareas** (`tasks.md` es un documento de trabajo local y no se versiona).
3. Un asistente (Claude Code, el *constructor*) implementa código, pruebas y documentación dentro del paso autorizado. Ver [`CLAUDE.md`](CLAUDE.md).
4. Un segundo asistente (el *auditor*) revisa cada entrega e informa hallazgos priorizados sin modificar archivos. Ver [`AGENTS.md`](AGENTS.md).
5. La persona responsable del proyecto resuelve las dudas, decide las correcciones y aprueba cada Pull Request.

El acuerdo está en [`docs/Proceso_Desarrollo.md`](docs/Proceso_Desarrollo.md); los pasos reutilizables están en `.claude/skills/` y `.agents/skills/`. Las especificaciones y los documentos de diseño están en español.

## Impacto / Roadmap

En desarrollo; aún sin métricas de producción publicadas.

Fases: 0 fundamentos (en curso) → 1 catálogo de fórmulas y vista previa → 2 MVP de lotes → 3 consulta y reportes → 4 mejoras. Ver [`docs/Roadmap.md`](docs/Roadmap.md).

## Licencia

[MIT](LICENSE)
