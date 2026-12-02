import hashlib
import json
import unittest

from urllib.request import Request, urlopen
from urllib.error import HTTPError

from app.config import (
    MODEL_DIRECTORY,
    MANIFEST_SHA256,
    FIELD_LIMITS,
    MAX_REQUEST_BYTES,
    MAX_MESSAGE_BYTES,
)

from src.artifacts import load_bundle
from src.inference import infer_http_json


BASE_URL = "http://127.0.0.1:8000"


def payload():
    return {
        "contract_version": "oe4.http.v1",
        "predictors": {
            "method": {
                "state": "present",
                "raw": "GET",
            },
            "path": {
                "state": "present",
                "raw": "/productos",
            },
            "query": {
                "state": "present",
                "raw": "categoria=libros",
            },
            "body": {
                "state": "absent",
                "raw": None,
            },
        },
    }


def request(path, data=None):
    content = (
        json.dumps(data).encode("utf-8")
        if data is not None
        else None
    )

    req = Request(
        BASE_URL + path,
        data=content,
        headers={"Content-Type": "application/json"},
    )

    with urlopen(req, timeout=5) as response:
        return json.load(response)


class TestInferenceService(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.bundle = load_bundle(
            MODEL_DIRECTORY,
            expected_manifest_sha256=MANIFEST_SHA256,
        )

    def test_disponibilidad(self):
        self.assertEqual(
            request("/health")["status"], "ok"
        )

    def test_modelo_preparado(self):
        self.assertEqual(
            request("/ready")["status"], "ready"
        )

    def test_identidad_modelo(self):
        result = request("/api/v1/model")

        self.assertEqual(result["candidate_id"], "F03")
        self.assertEqual(result["model_id"], "M02")
        self.assertEqual(result["bundle_version"], "1.2")
        self.assertEqual(result["n_features"], 23136)
        self.assertEqual(
            result["manifest_sha256"], MANIFEST_SHA256
        )

    def test_clasificacion(self):
        result = request("/api/v1/classify", payload())

        self.assertEqual(result["status"], "ok")

        self.assertIn(
            result["prediction"],
            ["benign", "sqli", "xss"],
        )

        self.assertGreaterEqual(
            result["timing"]["inference_ms"], 0
        )

        self.assertGreaterEqual(
            result["timing"]["processing_ms"],
            result["timing"]["inference_ms"],
        )

    def test_path_vacio(self):
        data = payload()
        data["predictors"]["path"]["raw"] = ""

        with self.assertRaises(HTTPError) as error:
            request("/api/v1/classify", data)

        self.assertEqual(error.exception.code, 422)

    def test_query_invalido(self):
        data = payload()
        data["predictors"]["query"]["raw"] = ""

        with self.assertRaises(HTTPError) as error:
            request("/api/v1/classify", data)

        self.assertEqual(error.exception.code, 422)

    def test_contrato_incorrecto(self):
        data = payload()
        data["contract_version"] = "invalid"

        with self.assertRaises(HTTPError) as error:
            request("/api/v1/classify", data)

        self.assertEqual(error.exception.code, 422)

    def test_campos_ausentes(self):
        data = payload()
        data["predictors"]["query"] = {
            "state": "absent",
            "raw": None,
        }

        result = request("/api/v1/classify", data)

        self.assertEqual(result["status"], "ok")

    def test_paridad_inferencia(self):
        data = payload()

        for path in [
            "/productos",
            "/categorias",
            "/catalogo",
        ]:
            with self.subTest(path=path):
                data["predictors"]["path"]["raw"] = path

                direct = infer_http_json(
                    json.dumps(data).encode("utf-8"),
                    vectorizer=self.bundle.vectorizer,
                    estimator=self.bundle.estimator,
                    field_limits=FIELD_LIMITS,
                    max_request_bytes=MAX_REQUEST_BYTES,
                    max_message_bytes=MAX_MESSAGE_BYTES,
                )

                remote = request("/api/v1/classify", data)

                self.assertEqual(
                    direct.predictions[0].value,
                    remote["prediction"],
                )

    def test_integridad_bundle(self):
        expected = {
            "manifest.json": MANIFEST_SHA256,
            "model.joblib": (
                "9cd217efc969c059f326d03634ab52432"
                "f7fe7ce81aff419115e018983ff243f"
            ),
        }

        for name, digest in expected.items():
            with self.subTest(file=name):
                content = (
                    MODEL_DIRECTORY / name
                ).read_bytes()

                self.assertEqual(
                    hashlib.sha256(content).hexdigest(),
                    digest,
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
