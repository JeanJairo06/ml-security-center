"""Perfil local externo: controles originales activos; solo helpers E2E de datos añadidos."""

from config.settings.base import *  # noqa: F403

DEBUG = False
APP_ENV = "oe604-qa"
APP_VERSION = "8c02e56"
SENTRY_DSN = ""
ALLOWED_HOSTS = ["inmobiliaria.qa.test", "localhost"]
RATELIMIT_ENABLED = True
CSP_REPORT_ONLY = False
INSTALLED_APPS = [*INSTALLED_APPS, "apps.e2e_support"]  # noqa: F405
MIDDLEWARE = list(MIDDLEWARE)  # noqa: F405
MIDDLEWARE.insert(MIDDLEWARE.index("django.middleware.security.SecurityMiddleware") + 1,
                  "whitenoise.middleware.WhiteNoiseMiddleware")
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

# HTTP exclusivamente dentro de la red privada; no es un perfil TLS/productivo.
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
TRUST_PROXY_HEADERS = False
