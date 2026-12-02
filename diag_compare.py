"""Compara inferencia nativa y FastAPI con observaciones HTTP ordinarias."""

import argparse
from contextlib import closing
from http.client import HTTPConnection, HTTPException
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns
from urllib.parse import urlsplit

CONTRACT_VERSION = "oe4.http.v1"
DEFAULT_URLS = (
    "http://catalogo.example/productos?categoria=libros",
    "https://biblioteca.example/horarios?",
    "https://museo.example/",
)


def observation(raw):
    state = "absent" if raw is None else "empty" if raw == "" else "present"
    return {"state": state, "raw": raw}


def build_content(method, path, query=None, body=None):
    fields = {"method": method, "path": path, "query": query, "body": body}
    return json.dumps({
        "contract_version": CONTRACT_VERSION,
        "predictors": {name: observation(raw) for name, raw in fields.items()},
    }, ensure_ascii=False).encode("utf-8")


def content_from_url(url):
    if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in url):
        raise ValueError("La URL contiene espacios sin codificar o caracteres de control")
    parts = urlsplit(url)
    if (
        parts.scheme not in {"http", "https"}
        or not parts.hostname
        or parts.username is not None
        or parts.password is not None
    ):
        raise ValueError("Se requiere una URL HTTP o HTTPS con host y sin credenciales")
    _ = parts.port  # Valida el puerto si está especificado.
    query = parts.query if "?" in url.partition("#")[0] else None
    return build_content("GET", parts.path or "/", query)


def call_api(route, content=None):
    started = perf_counter_ns()
    result = {"http_status": None, "response": None}
    try:
        # Loopback del contenedor seleccionado. HTTPConnection no usa proxies
        # del entorno ni sigue redirecciones.
        with closing(HTTPConnection("127.0.0.1", 8000, timeout=10)) as connection:
            method = "GET" if content is None else "POST"
            headers = {} if content is None else {"Content-Type": "application/json"}
            connection.request(method, route, body=content, headers=headers)
            response = connection.getresponse()
            result["http_status"] = response.status
            raw = response.read().decode("utf-8", errors="replace")
        try:
            result["response"] = json.loads(raw)
        except ValueError:
            result["response"] = raw
    except (OSError, HTTPException) as exc:
        result["error"] = str(exc)
    result["elapsed_ms"] = round((perf_counter_ns() - started) / 1_000_000, 4)
    return result


def probe():
    # Se ejecuta dentro de la imagen que sirve el modelo, con su propio runtime.
    from app.config import (
        FIELD_LIMITS,
        MANIFEST_SHA256,
        MAX_MESSAGE_BYTES,
        MAX_REQUEST_BYTES,
        MODEL_DIRECTORY,
    )
    from src.artifacts import load_bundle
    from src.inference import infer_http_json

    cases = json.load(sys.stdin)
    bundle = load_bundle(MODEL_DIRECTORY, expected_manifest_sha256=MANIFEST_SHA256)
    model = call_api("/api/v1/model")
    metadata = model["response"]
    native_identity = {
        "model_id": bundle.model_id,
        "bundle_version": bundle.bundle_version,
        "experiment_id": bundle.experiment_id,
        "contract_version": bundle.contract_version,
        "manifest_sha256": MANIFEST_SHA256,
    }
    identity_matches = (
        model["http_status"] == 200
        and isinstance(metadata, dict)
        and all(metadata.get(key) == value for key, value in native_identity.items())
    )

    rows = []
    for content in cases:
        content = content.encode("utf-8")
        started = perf_counter_ns()
        native = {}
        try:
            batch = infer_http_json(
                content,
                vectorizer=bundle.vectorizer,
                estimator=bundle.estimator,
                field_limits=FIELD_LIMITS,
                max_request_bytes=MAX_REQUEST_BYTES,
                max_message_bytes=MAX_MESSAGE_BYTES,
            )
            native["prediction"] = batch.predictions[0].value
        except Exception as exc:
            native["error"] = f"{type(exc).__name__}: {exc}"
        native["elapsed_ms"] = round((perf_counter_ns() - started) / 1_000_000, 4)
        api = call_api("/api/v1/classify", content)
        rows.append({"native": native, "api": api})
    print(json.dumps({"model": model, "identity_matches": identity_matches, "rows": rows}))


def probe_container(container, cases):
    # Sin copiar archivos al contenedor operativo. Las observaciones viajan por stdin.
    source = Path(__file__).read_text(encoding="utf-8")
    result = subprocess.run(
        ["docker", "exec", "-i", "--", container, "python", "-c", source, "--probe"],
        input=json.dumps([case.decode("utf-8") for case in cases]),
        text=True,
        capture_output=True,
        timeout=60,
        check=True,
    )
    return json.loads(result.stdout)


def summarize(candidate, version, result):
    metadata = result["model"]["response"]
    identity_ok = (
        result["identity_matches"]
        and isinstance(metadata, dict)
        and metadata.get("candidate_id") == candidate
        and metadata.get("bundle_version") == version
        and metadata.get("contract_version") == CONTRACT_VERSION
    )
    result["identity_matches"] = identity_ok
    for row in result["rows"]:
        api = row["api"]
        response = api["response"]
        valid = (
            api["http_status"] == 200
            and isinstance(response, dict)
            and response.get("status") == "ok"
            and response.get("candidate_id") == candidate
            and response.get("bundle_version") == version
            and response.get("contract_version") == CONTRACT_VERSION
            and isinstance(metadata, dict)
            and response.get("model_id") == metadata.get("model_id")
        )
        if valid:
            row["prediction"] = response.get("prediction")
        row["native_api_match"] = (
            identity_ok and valid and row.get("prediction") is not None
            and row["prediction"] == row["native"].get("prediction")
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", action="append", help="URL HTTP(S) benigna como dato; repetible")
    parser.add_argument("--baseline-only", action="store_true", help="Comprueba solo F03")
    parser.add_argument("--f03-container", default="ml-security-center-inference-1")
    parser.add_argument("--experimental-container", default="ml-security-center-t1-exp-01-inference-1")
    args = parser.parse_args()
    try:
        cases = [content_from_url(url) for url in args.url or DEFAULT_URLS]
    except ValueError as exc:
        parser.error(str(exc))
    if not args.url:
        cases.append(build_content("POST", "/api/v1/comentarios", body='{"valoracion":5}'))

    candidates = [("F03", "1.2", args.f03_container)]
    if not args.baseline_only:
        candidates.append(("T1-EXP-01", "1.4", args.experimental_container))

    models = {}
    for candidate, version, container in candidates:
        try:
            result = probe_container(container, cases)
            summarize(candidate, version, result)
        except subprocess.CalledProcessError as exc:
            error = exc.stderr.strip() or f"docker exec terminó con código {exc.returncode}"
            models[candidate] = {"error": error}
        except subprocess.TimeoutExpired as exc:
            models[candidate] = {"error": f"{container} excedió {exc.timeout} segundos"}
        except (OSError, ValueError) as exc:
            models[candidate] = {"error": str(exc)}
        else:
            models[candidate] = result

    rows = []
    for index, content in enumerate(cases):
        row = {"request": json.loads(content), "results": {}}
        for candidate, result in models.items():
            if "rows" in result:
                row["results"][candidate] = result["rows"][index]
        if len(row["results"]) == 2 and all(
            result.get("prediction") is not None for result in row["results"].values()
        ):
            left, right = row["results"].values()
            row["models_agree"] = left["prediction"] == right["prediction"]
        rows.append(row)

    all_match = all(
        result.get("identity_matches", False) and all(
            row["native_api_match"] for row in result["rows"]
        ) for result in models.values()
    )
    for result in models.values():
        result.pop("rows", None)
    print(json.dumps({"models": models, "cases": rows, "native_api_match": all_match},
                     indent=2, ensure_ascii=False))
    return 0 if all_match else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--probe"]:
        probe()
    else:
        sys.exit(main())
