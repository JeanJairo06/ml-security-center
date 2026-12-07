"""Preparación/restauración local; no clasifica entradas ni ejecuta E3–E5."""

import argparse
import base64
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seed", "restore"))
    parser.add_argument("qa_directory", type=Path)
    parser.add_argument("--runtime-image", default="ml-security-center-web:dev")
    args = parser.parse_args()
    directory = args.qa_directory.resolve()
    directory.relative_to(Path("/tmp/opencode").resolve())
    if directory == Path("/tmp/opencode") or not (directory / "artisan").is_file():
        parser.error("Se requiere una copia QA independiente bajo /tmp/opencode.")
    if any((directory / name).exists() for name in (".env", ".env.testing", "bootstrap/cache/config.php")):
        parser.error("La copia debe carecer de .env, .env.testing y configuración cacheada.")
    directory.chmod(0o700)
    if hashlib.sha256((directory / "composer.lock").read_bytes()).hexdigest() != "07a7642a737971b2031dc3ef08521ce84bba0785220e07f237a760326cc3a208":
        parser.error("El lock no coincide con Fermenta fb7e385; no preparar otra versión implícitamente.")

    database = directory / "oe604-qa.sqlite"
    baseline = directory / "oe604-baseline.sqlite"
    checksum = directory / "oe604-baseline.sha256"
    if args.action == "restore":
        if hashlib.sha256(baseline.read_bytes()).hexdigest() != checksum.read_text().strip():
            raise ValueError("La huella de la base ficticia restaurable no coincide.")
        with closing(sqlite3.connect(baseline)) as source, closing(sqlite3.connect(database)) as target:
            source.backup(target)
        os.chmod(database, 0o600)
        print("Base QA restaurada desde la baseline ficticia verificada; sin inferencia.")
        return

    if baseline.exists() or checksum.exists():
        parser.error("No se sobrescriben bases existentes; usar restore o una nueva copia QA.")
    if database.exists() and database.stat().st_size:
        with closing(sqlite3.connect(database)) as connection:
            if connection.execute("SELECT COUNT(*) FROM companies").fetchone()[0]:
                parser.error("La base QA ya contiene empresas; no se sobrescribe.")
    database.touch(mode=0o600, exist_ok=True)
    os.chmod(database, 0o600)
    environment = {
        **os.environ,
        "APP_ENV": "testing", "APP_DEBUG": "false",
        "APP_KEY": "base64:" + base64.b64encode(secrets.token_bytes(32)).decode(),
        "DB_CONNECTION": "sqlite", "DB_DATABASE": "/app/oe604-qa.sqlite",
        "CACHE_STORE": "array", "DASHBOARD_CACHE_STORE": "array", "SESSION_DRIVER": "array",
        "MAIL_MAILER": "array", "QUEUE_CONNECTION": "sync", "BROADCAST_CONNECTION": "null",
        "LOG_CHANNEL": "null", "DOCUMENT_LOOKUP_ENABLED": "false",
        "HOME": "/tmp",
    }
    names = ("APP_ENV", "APP_DEBUG", "APP_KEY", "DB_CONNECTION", "DB_DATABASE", "CACHE_STORE",
             "DASHBOARD_CACHE_STORE", "SESSION_DRIVER", "MAIL_MAILER", "QUEUE_CONNECTION",
             "BROADCAST_CONNECTION", "LOG_CHANNEL", "DOCUMENT_LOOKUP_ENABLED", "HOME")
    command = ["docker", "run", "--rm", "--network", "none", "--user", f"{os.getuid()}:{os.getgid()}",
               "--entrypoint", "php", "--workdir", "/app",
               "--mount", f"type=bind,src={directory},dst=/app",
               "--mount", f"type=bind,src={Path(__file__).parent.resolve()},dst=/qa,readonly"]
    for name in names:
        command.extend(["--env", name])
    command.append(args.runtime_image)
    subprocess.run([*command, "artisan", "migrate", "--force", "--no-interaction"], env=environment, check=True)
    subprocess.run([
        *command, "artisan", "tinker", "--execute",
        'try { require "/qa/seed.php"; } catch (\\Throwable $error) { fwrite(STDERR, "No se completó la fixture QA.\\n"); exit(1); }',
    ], env=environment, check=True)
    with closing(sqlite3.connect(database)) as source:
        expected = {"companies": 1, "branches": 1, "users": 1, "clients": 1, "products": 2, "orders": 0, "sales": 0}
        for table, count in expected.items():
            if source.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] != count:
                raise ValueError("La fixture no satisface los conteos prefijados; no crear baseline.")
        with closing(sqlite3.connect(baseline)) as target:
            source.backup(target)
    os.chmod(baseline, 0o600)
    checksum.write_text(hashlib.sha256(baseline.read_bytes()).hexdigest() + "\n")
    os.chmod(checksum, 0o600)
    print(json.dumps({"baseline_created": True, "directory": str(directory), "network": "none"}))


if __name__ == "__main__":
    main()
