#!/bin/sh
set -eu

if [ -z "${DB_DATABASE:-}" ] || [ "${DB_DATABASE#/}" = "$DB_DATABASE" ]; then
    printf '%s\n' 'DB_DATABASE debe ser una ruta absoluta.' >&2
    exit 1
fi

database_directory=${DB_DATABASE%/*}

if [ ! -d "$database_directory" ] || [ ! -w "$database_directory" ]; then
    printf '%s\n' 'El directorio SQLite no existe o no permite escritura.' >&2
    exit 1
fi

if [ ! -e "$DB_DATABASE" ]; then
    (umask 077 && touch "$DB_DATABASE")
fi

chmod 600 "$DB_DATABASE"
php artisan migrate --force --no-interaction

exec "$@"
