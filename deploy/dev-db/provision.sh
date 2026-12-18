#!/usr/bin/env bash
# Crea los roles y la base de desarrollo. Se usa en el servidor de desarrollo (inicialización de la imagen oficial,
# solo con el volumen vacío) y en la CI (dentro del contenedor del servicio).
#
# Variables opcionales:
#   POSTGRES_USER       rol administrador (por defecto: postgres)
#   DEV_PASSWORD_FILE   archivo con la clave de appweb_dev  (por defecto: /run/secrets/dev_password)
#   TEST_PASSWORD_FILE  archivo con la clave de appweb_test (por defecto: /run/secrets/test_password)
#
# Las claves nunca pasan por la línea de órdenes ni se imprimen: psql las lee de los archivos.
#
# La imagen ejecuta este archivo si tiene permiso de ejecución y, si no, lo carga en su propia
# shell; por eso todo va dentro de un subshell, que no altera las opciones de quien lo llama.
(
    set +x
    set -euo pipefail

    export DEV_PASSWORD_FILE="${DEV_PASSWORD_FILE:-/run/secrets/dev_password}"
    export TEST_PASSWORD_FILE="${TEST_PASSWORD_FILE:-/run/secrets/test_password}"

    for file in "$DEV_PASSWORD_FILE" "$TEST_PASSWORD_FILE"; do
        if [ ! -r "$file" ] || ! grep -q '[^[:space:]]' "$file"; then
            echo "provision.sh: archivo de clave ilegible o vacío: $file" >&2
            exit 1
        fi
    done

    # Los SET evitan que el servidor registre las sentencias con claves, también si fallan.
    psql --no-psqlrc --quiet --set=ON_ERROR_STOP=1 \
        --username="${POSTGRES_USER:-postgres}" --dbname=postgres <<'SQL'
SET log_statement = 'none';
SET log_min_duration_statement = -1;
SET log_min_error_statement = 'panic';

\set dev_password `cat "$DEV_PASSWORD_FILE"`
\set test_password `cat "$TEST_PASSWORD_FILE"`

CREATE ROLE appweb_dev LOGIN
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS
    PASSWORD :'dev_password';

CREATE ROLE appweb_test LOGIN CREATEDB
    NOSUPERUSER NOCREATEROLE NOREPLICATION NOBYPASSRLS
    PASSWORD :'test_password';

CREATE DATABASE appweb_dev OWNER appweb_dev;
REVOKE CONNECT, TEMPORARY ON DATABASE appweb_dev FROM PUBLIC;
SQL

    echo "provision.sh: roles appweb_dev y appweb_test y base appweb_dev creados."
)
