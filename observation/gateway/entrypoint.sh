#!/bin/sh
set -eu

if [ -z "${OE6_INTEGRATION_TOKEN:-}" ] && [ -z "${OE6_INTEGRATION_ID:-}" ]; then
    OE6_INTEGRATION_ID=unconfigured
    OE6_INTEGRATION_TOKEN=0000000000000000000000000000000000000000000000000000000000000000
fi
case "${OE6_INTEGRATION_TOKEN:-}" in
    *[!0-9a-f]*|'') exit 1 ;;
esac
[ "${#OE6_INTEGRATION_TOKEN}" -eq 64 ]
case "${OE6_INTEGRATION_ID:-}" in
    ''|*[!A-Za-z0-9_-]*) exit 1 ;;
esac
[ "${#OE6_INTEGRATION_ID}" -le 80 ]
envsubst '${OE6_INTEGRATION_ID} ${OE6_INTEGRATION_TOKEN}' < /etc/nginx/gateway.conf.template > /etc/nginx/conf.d/default.conf
chmod 0600 /etc/nginx/conf.d/default.conf
exec nginx -g 'daemon off;'
