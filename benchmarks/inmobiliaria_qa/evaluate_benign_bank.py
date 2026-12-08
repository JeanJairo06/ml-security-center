"""Perfil Inmobiliaria del ejecutor nativo común; una pasada, sin reintentos."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fermenta_qa"))
from evaluate_benign_bank import execute_evaluation, sha

COLLECTION_SHA256 = "328f27c115b2bb6c3b6c583e9d9df2e6a090e3d4c90a0b1b61d03f9c0e8ff8a8"
FREEZE_SHA256 = "418d206d87581ef755da730d05557e48f265b2ec78304891f7ef0c02cc87b4d4"
FUNCTIONAL_SHA256 = "14d831aa79b8846ca9c2759c44fa98dc54c57c6329df51b5db59f65629b8760b"
SOURCE_COMMIT = "8c02e56d2104b13e44486036acb713d3a91789df"


def preflight():
    directory = HERE / "benign_v1"
    raw = (directory / "collection.json").read_bytes()
    frozen = (directory / "freeze.json").read_bytes()
    if sha(raw) != COLLECTION_SHA256 or sha(frozen) != FREEZE_SHA256:
        raise ValueError("Colección/manifiesto distintos del banco autorizado.")
    collection, manifest = json.loads(raw), json.loads(frozen)
    cases = collection["scenarios"]
    if collection["source_commit"] != SOURCE_COMMIT or len(cases) != 14 or len({c["scenario_id"] for c in cases}) != 14:
        raise ValueError("Se requieren las catorce entradas del commit autorizado.")
    if any(c["reference"]["label"] != "benign" or c["reference"]["prediction_used"]
           or c["reference"]["exact_payload_executed"] for c in cases):
        raise ValueError("La referencia congelada no coincide con su alcance declarativo.")
    if sha((HERE / "collection.py").read_bytes()) != manifest["builder_sha256"]:
        raise ValueError("Constructor congelado alterado.")
    functional = Path("/reference/portability.json").read_bytes()
    if sha(functional) != FUNCTIONAL_SHA256:
        raise ValueError("La evidencia funcional previa fue alterada.")
    business = json.loads(functional)
    if not business["business"]["all_passed"] or set(business["http"]["completed_operations"]) != {c["semantic_http_operation_key"] for c in cases}:
        raise ValueError("Las ramas semánticas no coinciden con las operaciones acreditadas.")
    review = Path("/evidence/preflight.json").read_bytes()
    reviewed = json.loads(review)
    if (reviewed["collection_sha256"] != COLLECTION_SHA256 or reviewed["freeze_sha256"] != FREEZE_SHA256
            or not reviewed["current_user_authorizes_descriptive_inference"]
            or reviewed["references_reviewed"] != 14 or reviewed["source_blobs_verified"] != 7
            or reviewed["functional_evidence_sha256"] != FUNCTIONAL_SHA256):
        raise ValueError("Falta la ratificación/revisión previa de este banco.")
    return collection, manifest, sha(review)


def main():
    collection, manifest, review_sha = preflight()
    execute_evaluation(collection, manifest, review_sha, profile={
        "directory": HERE / "benign_v1",
        "collection_sha256": COLLECTION_SHA256, "freeze_sha256": FREEZE_SHA256,
        "evidence_id": "OE604-INMOBILIARIA-BENIGN-BANK-V1-NATIVE",
        "reference_commit": "9dfac9fc5e64076cb17b05244e636ee0cc514118",
        "source_metadata": {"source_commit": SOURCE_COMMIT, "entrypoint_sha256": sha(Path(__file__).read_bytes()),
                            "functional_evidence_sha256": FUNCTIONAL_SHA256},
        "reference_scope": "Benignas por diseño, fuentes fijadas y ratificación expresa del tesista; catorce ramas HTTP acreditadas, no ejecución exacta de sobres simbólicos ni firma independiente del asesor.",
        "coverage_metadata": {"unique_exact_envelopes": manifest["audit"]["unique_exact"],
                              "unique_canonical_envelopes": manifest["audit"]["unique_canonical"],
                              "semantic_http_operations_previously_verified": 14,
                              "exact_frozen_payloads_executed_as_business_requests": False},
    })


if __name__ == "__main__":
    main()
