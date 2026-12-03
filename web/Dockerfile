FROM php:8.3-cli-bookworm AS backend

WORKDIR /app

RUN apt-get update && apt-get install -y \
    git \
    curl \
    unzip \
    libpq-dev \
    libsqlite3-dev \
    libonig-dev \
    libzip-dev \
    libicu-dev \
    && docker-php-ext-install \
        pdo_pgsql \
        pdo_sqlite \
        mbstring \
        zip \
        intl \
        bcmath \
    && rm -rf /var/lib/apt/lists/*

COPY --from=composer:2 /usr/bin/composer /usr/local/bin/composer

COPY . .

RUN COMPOSER_ALLOW_SUPERUSER=1 composer install \
    --no-interaction \
    --prefer-dist \
    --optimize-autoloader

FROM node:24-bookworm-slim AS frontend

WORKDIR /app

COPY --from=backend /app /app

RUN npm ci && npm run build

FROM backend AS runtime

COPY --from=frontend /app/public/build /app/public/build

RUN printf '%s\n' '# Entorno de pruebas sin secretos' \
    > /app/.env.testing

RUN chown -R www-data:www-data \
    /app/storage \
    /app/bootstrap/cache

RUN mkdir -p /var/lib/ml-security-center \
    && chown -R www-data:www-data /var/lib/ml-security-center \
    && chmod 755 /app/docker-entrypoint.sh

USER www-data

ENTRYPOINT ["/app/docker-entrypoint.sh"]

EXPOSE 8000

CMD ["php", "artisan", "serve", "--host=0.0.0.0", "--port=8000"]
