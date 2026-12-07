"""Orquestación QA explícita; secretos generados fuera de Git, sin captura ni inferencia."""

import base64
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
QA = Path(os.getenv("FERMENTA_QA_DIRECTORY", "/tmp/opencode/fermenta-qa-fb7e385")).resolve()
PRIVATE = Path(os.getenv("FERMENTA_QA_SECRETS", "/tmp/opencode/oe604-http-private")).resolve()
COMPOSE = Path(__file__).with_name("compose.http.yaml")


def write_private(name, content):
    descriptor = os.open(PRIVATE / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        stream.write(content)


def compose(*arguments, input=None):
    environment = {**os.environ, "FERMENTA_QA_DIRECTORY": str(QA), "FERMENTA_QA_SECRETS": str(PRIVATE)}
    return subprocess.run(["docker", "compose", "-f", str(COMPOSE), *arguments], env=environment,
                          cwd=ROOT, text=True, input=input, check=True)


def prepare():
    QA.relative_to(Path("/tmp/opencode"))
    PRIVATE.relative_to(Path("/tmp/opencode"))
    if PRIVATE == QA or PRIVATE == Path("/tmp/opencode"):
        raise ValueError("El directorio privado debe ser independiente de la copia QA.")
    if hashlib.sha256((QA / "composer.lock").read_bytes()).hexdigest() != "07a7642a737971b2031dc3ef08521ce84bba0785220e07f237a760326cc3a208":
        raise ValueError("La copia QA no tiene el lock autorizado.")
    PRIVATE.mkdir(mode=0o700, exist_ok=True)
    if any(PRIVATE.iterdir()):
        raise ValueError("El directorio privado debe estar vacío; no se sobrescriben secretos.")
    PRIVATE.chmod(0o700)
    state = {name: secrets.token_hex(24) for name in (
        "password", "mysql_password", "root_password", "redis_password", "reverb_key", "reverb_secret",
    )}
    write_private("state.json", json.dumps(state))
    write_private("mysql.env", f"MYSQL_DATABASE=oe604_fermenta_qa\nMYSQL_USER=qa\nMYSQL_PASSWORD={state['mysql_password']}\nMYSQL_ROOT_PASSWORD={state['root_password']}\n")
    write_private("redis.env", f"REDIS_PASSWORD={state['redis_password']}\n")
    values = {
        "APP_NAME": "FermentaQA", "APP_ENV": "qa", "APP_DEBUG": "false", "HOME": "/tmp",
        "APP_KEY": "base64:" + base64.b64encode(secrets.token_bytes(32)).decode(),
        "APP_URL": "http://app.fermenta.test", "TENANT_APP_DOMAIN": "app.fermenta.test",
        "DB_CONNECTION": "mysql", "DB_HOST": "mysql", "DB_DATABASE": "oe604_fermenta_qa",
        "DB_USERNAME": "qa", "DB_PASSWORD": state["mysql_password"], "DB_TIMEZONE": "+00:00",
        "REDIS_HOST": "redis", "REDIS_PASSWORD": state["redis_password"],
        "CACHE_STORE": "redis", "DASHBOARD_CACHE_STORE": "redis", "SESSION_DRIVER": "redis",
        "SESSION_SECURE_COOKIE": "false", "SESSION_DOMAIN": "", "QUEUE_CONNECTION": "redis",
        "MAIL_MAILER": "array", "LOG_CHANNEL": "null", "DOCUMENT_LOOKUP_ENABLED": "false",
        "FCM_ENABLED": "false", "FIREBASE_VAPID_KEY": "",
        "BROADCAST_CONNECTION": "reverb", "REVERB_APP_ID": "oe604-qa",
        "REVERB_APP_KEY": state["reverb_key"], "REVERB_APP_SECRET": state["reverb_secret"],
        "REVERB_HOST": "reverb", "REVERB_PORT": "6001", "REVERB_SCHEME": "http",
        "XDEBUG_MODE": "off", "QA_HTTP_PASSWORD": state["password"],
    }
    write_private("app.env", "".join(f"{name}='{value}'\n" for name, value in values.items()))
    nginx = (QA / "docker/nginx/production.conf").read_text().replace("__REVERB_SERVER_PORT__", "6001")
    nginx = nginx.replace("access_log /var/log/nginx/access.log;", "access_log off;")
    nginx = nginx.replace("error_log /var/log/nginx/error.log;", "error_log /var/log/nginx/error.log crit;")
    write_private("nginx.conf", nginx)
    print("Configuración QA y secretos temporales creados fuera de Git, permisos 0600.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Uso: http_session.py prepare|compose <argumentos>|client [flujos]")
    if sys.argv[1] == "prepare":
        prepare()
    elif sys.argv[1] == "compose":
        compose(*sys.argv[2:])
    elif sys.argv[1] == "client":
        state = json.loads((PRIVATE / "state.json").read_text())
        compose("run", "--rm", "-T", "client", *sys.argv[2:], input=json.dumps({"password": state["password"]}))
    else:
        raise SystemExit("Acción fuera del protocolo")
