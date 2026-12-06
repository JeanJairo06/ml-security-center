FROM nginx:1.28-alpine

RUN apk add --no-cache gettext
COPY gateway.conf.template /etc/nginx/gateway.conf.template
COPY entrypoint.sh /usr/local/bin/oe6-gateway-entrypoint
RUN chmod 0555 /usr/local/bin/oe6-gateway-entrypoint

ENTRYPOINT ["/usr/local/bin/oe6-gateway-entrypoint"]
