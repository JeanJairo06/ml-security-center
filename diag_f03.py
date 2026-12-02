import json
import urllib.error
import urllib.request
from collections import Counter, defaultdict

from src.artifacts import load_bundle
from src.contracts import CLASS_ORDER, HTTP_CONTRACT_VERSION
from src.inference import infer_http_json
from src.representation import MAX_TEXT_LENGTH
from app.config import (
    MODEL_DIRECTORY,
    MANIFEST_SHA256,
    FIELD_LIMITS,
    MAX_REQUEST_BYTES,
    MAX_MESSAGE_BYTES,
)

FASTAPI_URL = "http://127.0.0.1:8000/api/v1/classify"
KNOWN = {c.value for c in CLASS_ORDER}

bundle = load_bundle(MODEL_DIRECTORY, expected_manifest_sha256=MANIFEST_SHA256)
VECTORIZER = bundle.vectorizer
ESTIMATOR = bundle.estimator


# ---------------------------------------------------------------
# Construccion del mensaje segun el contrato oe4.http.v1
# method y path son siempre "present"; query y body pueden ser
# present / empty / absent. Convencion: "" = absent, ":empty" = empty.
# ---------------------------------------------------------------
def obs(value):
    if value == "":
        return {"state": "absent", "raw": None}
    if value == ":empty":
        return {"state": "empty", "raw": ""}
    return {"state": "present", "raw": value}


def build_content(method, path, query, body):
    envelope = {
        "contract_version": HTTP_CONTRACT_VERSION,
        "predictors": {
            "method": {"state": "present", "raw": method.upper()},
            "path": {"state": "present", "raw": path},
            "query": obs(query),
            "body": obs(body),
        },
    }
    return json.dumps(envelope, ensure_ascii=False).encode("utf-8")


# ---------------------------------------------------------------
# Inferencia nativa (misma llamada que usa el servicio)
# ---------------------------------------------------------------
def call_native(content):
    try:
        batch = infer_http_json(
            content,
            vectorizer=VECTORIZER,
            estimator=ESTIMATOR,
            field_limits=FIELD_LIMITS,
            max_request_bytes=MAX_REQUEST_BYTES,
            max_message_bytes=MAX_MESSAGE_BYTES,
        )
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}
    return {
        "label": batch.predictions[0].value,
        "kind": batch.score_kind,
        "scores": {
            c.value: round(float(s), 4)
            for c, s in zip(batch.classes, batch.scores[0])
        },
    }


# ---------------------------------------------------------------
# FastAPI: se envia exactamente el mismo mensaje JSON
# ---------------------------------------------------------------
def find_label(obj):
    if isinstance(obj, str):
        return obj if obj in KNOWN else None
    if isinstance(obj, dict):
        for v in obj.values():
            r = find_label(v)
            if r:
                return r
    if isinstance(obj, list):
        for v in obj:
            r = find_label(v)
            if r:
                return r
    return None


def call_fastapi(content):
    req = urllib.request.Request(
        FASTAPI_URL,
        data=content,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            body = json.loads(r.read())
        return {"label": find_label(body), "raw": body}
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.read().decode()[:200]}"}
    except Exception as e:
        return {"error": repr(e)}


# ---------------------------------------------------------------
# Cobertura: cuantos n-gramas distintos del texto de cada campo
# existen en el vocabulario aprendido (min_df=5). Si un campo da
# 0/N, el modelo es "ciego" a ese campo para ese payload.
# ---------------------------------------------------------------
def coverage(method, path, query, body):
    tv = getattr(VECTORIZER, "text_vectorizer", VECTORIZER)
    texts = {
        "method": method.upper(),
        "path": path,
        "query": "" if query == ":empty" else query,
        "body": "" if body == ":empty" else body,
    }
    out = {}
    try:
        for field in tv.fields:
            vec = tv.vectorizers.get(field)
            text = texts.get(field, "")[:MAX_TEXT_LENGTH]
            if vec is None or not text:
                out[field] = "-"
                continue
            grams = set(vec.build_analyzer()(text))
            known = sum(1 for g in grams if g in vec.vocabulary_)
            out[field] = f"{known}/{len(grams)}"
    except Exception as e:
        out["error"] = repr(e)
    return out


def describe_model():
    tv = getattr(VECTORIZER, "text_vectorizer", VECTORIZER)
    print("Vectorizador :", type(VECTORIZER).__name__)
    print("Estimador    :", type(ESTIMATOR).__name__,
          getattr(ESTIMATOR, "MODEL_ID", "?"), getattr(ESTIMATOR, "SCORE_KIND", "?"))
    try:
        print("Campos       :", tv.fields, "| ngram_range:", tv.ngram_range)
        for f in tv.fields:
            v = tv.vectorizers.get(f)
            size = len(v.vocabulary_) if v is not None else 0
            print(f"  vocabulario {f:6s}: {size} n-gramas")
        print("lowercase    : False  (distingue mayusculas/minusculas)")
        print("decodificado : NINGUNO (el modelo ve el texto crudo)")
    except Exception as e:
        print("No pude describir el vectorizador:", repr(e))
    print()


# ---------------------------------------------------------------
# CASOS: (esperada, metodo, path, query, body)
# "" = ausente, ":empty" = presente pero vacio
# ---------------------------------------------------------------
CASES = [
    # ---- BENIGN ----
    ("benign", "GET", "/api/v1/search", "q=union+station+schedule", ""),
    ("benign", "GET", "/blog/posts", "title=How+to+select+a+laptop&order=asc", ""),
    ("benign", "POST", "/api/v1/comments", "", '{"text":"Me gusta <b>este</b> curso","rating":5}'),
    ("benign", "GET", "/docs/script-tutorial", "lang=es", ""),
    ("benign", "POST", "/api/v1/login", "", '{"user":"maria","password":"Cl4ve!segura"}'),
    ("benign", "GET", "/api/v1/items", "name=O'Brien", ""),
    ("benign", "GET", "/health", ":empty", ""),

    # ---- SQLI ----
    ("sqli", "GET", "/search", "q=' UNION SELECT username,password FROM users--", ""),
    ("sqli", "GET", "/search", "q=%27%20UNION%20SELECT%20username%2Cpassword%20FROM%20users--", ""),
    ("sqli", "GET", "/items", "id=1; DROP TABLE users;--", ""),
    ("sqli", "GET", "/items", "id=1 AND SLEEP(5)", ""),
    ("sqli", "GET", "/login", "user=admin'--&pass=x", ""),
    ("sqli", "POST", "/login", "", '{"user":"admin\' OR \'a\'=\'a","password":"x"}'),
    ("sqli", "POST", "/login", "", "user=admin%27%20OR%201%3D1--&pass=x"),
    ("sqli", "GET", "/items/1%2527%2520OR%25201%253D1--", "", ""),
    ("sqli", "GET", "/items", "id=1/**/UNION/**/SELECT/**/null,null--", ""),
    ("sqli", "GET", "/items", "id=1 uNiOn SeLeCt null--", ""),

    # ---- XSS ----
    ("xss", "GET", "/buscar", "q=<script>alert(document.cookie)</script>", ""),
    ("xss", "GET", "/buscar", "q=%3Cscript%3Ealert(1)%3C%2Fscript%3E", ""),
    ("xss", "GET", "/perfil", "bio=<svg onload=alert(1)>", ""),
    ("xss", "GET", "/redirect", "url=javascript:alert(1)", ""),
    ("xss", "POST", "/api/v1/comments", "", '{"text":"<iframe src=javascript:alert(1)>"}'),
    ("xss", "POST", "/api/v1/comments", "", '{"text":"\\u003cscript\\u003ealert(1)\\u003c/script\\u003e"}'),
    ("xss", "GET", "/perfil", "x=\"><img src=x onerror=alert(1)>", ""),
    ("xss", "GET", "/p/<body onload=alert(1)>", "", ""),
    ("xss", "GET", "/buscar", "q=<ScRiPt>alert(1)</sCrIpT>", ""),
]


def main():
    print("DIAGNOSTICO F03 v3 (contrato", HTTP_CONTRACT_VERSION + ")")
    describe_model()

    rows = []
    for idx, (expected, method, path, query, body) in enumerate(CASES):
        content = build_content(method, path, query, body)
        native = call_native(content)
        api = call_fastapi(content)

        n_label = native.get("label")
        a_label = api.get("label")
        hit = n_label == expected
        equiv = n_label is not None and n_label == a_label

        print("=" * 60)
        print(f"Esperada : {expected}")
        print(f"{method} {path}")
        print(f"Query    : {query!r}")
        print(f"Body     : {body!r}")
        if "error" in native:
            print(f"Nativo   : ERROR -> {native['error']}")
        else:
            print(f"Nativo   : {n_label} ({native['kind']}) {native['scores']}")
        if "error" in api:
            print(f"FastAPI  : ERROR -> {api['error']}")
        else:
            print(f"FastAPI  : {a_label}")
        print(f"N-gramas conocidos/distintos: {coverage(method, path, query, body)}")
        if idx == 0 and "raw" in api:
            print(f"[Respuesta cruda FastAPI, 1er caso] {json.dumps(api['raw'], ensure_ascii=False)}")
        print(f"Acierto  : {'SI' if hit else 'NO'} | Equivalencia: {'PASS' if equiv else 'FAIL'}")
        rows.append((expected, n_label, hit, equiv))

    print("\n" + "#" * 60)
    print("RESUMEN POR CLASE")
    for cls in ("benign", "sqli", "xss"):
        sub = [r for r in rows if r[0] == cls]
        print(f"  {cls:7s}: {sum(1 for r in sub if r[2])}/{len(sub)} aciertos")
    print(f"  TOTAL  : {sum(1 for r in rows if r[2])}/{len(rows)} aciertos")

    print("\nMATRIZ DE CONFUSION (filas = esperada, columnas = predicha)")
    table = defaultdict(Counter)
    for expected, pred, _, _ in rows:
        table[expected][pred or "error"] += 1
    cols = ["benign", "sqli", "xss", "error"]
    print("          " + "".join(f"{c:>8s}" for c in cols))
    for cls in ("benign", "sqli", "xss"):
        print(f"  {cls:7s} " + "".join(f"{table[cls][c]:>8d}" for c in cols))

    eq = sum(1 for r in rows if r[3])
    print(f"\nEquivalencia nativo/FastAPI: {eq}/{len(rows)}",
          "PASS" if eq == len(rows) else "FAIL")


main()
