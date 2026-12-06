#!/bin/sh
set -eu

case "${OE6_INTEGRATION_TOKEN:-}" in
    *[!0-9a-f]*|'') exit 1 ;;
esac
[ "${#OE6_INTEGRATION_TOKEN}" -eq 64 ]
envsubst '${OE6_INTEGRATION_TOKEN}' < /etc/nginx/gateway.conf.template > /etc/nginx/conf.d/default.conf
exec nginx -g 'daemon off;'
