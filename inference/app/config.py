from hashlib import sha256
from os import environ
from pathlib import Path

from src.artifacts import load_bundle

CANDIDATE_ID = environ.get("INFERENCE_CANDIDATE", "F03")
MODEL_DIRECTORY = Path("/models") / CANDIDATE_ID
if CANDIDATE_ID == "F03":
    MANIFEST_SHA256 = "cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20"
elif CANDIDATE_ID == "T1-EXP-01":
    MANIFEST_SHA256 = "c4e303e8a959b30417e271d8be97c7873528390ce8e943cb7e17a4cee4f3637c"
else:
    raise ValueError(f"Candidato de inferencia desconocido: {CANDIDATE_ID}")

EVIDENCE_SHA256 = "eec3bc0ab503b88ea7d052295ec7daca254c29065acc3751833dbdd2d6597bc1"


def load_active_bundle():
    if CANDIDATE_ID == "T1-EXP-01":
        evidence = (MODEL_DIRECTORY / "evidence.json").read_bytes()
        if sha256(evidence).hexdigest() != EVIDENCE_SHA256:
            raise ValueError("Evidence integrity mismatch")
    return load_bundle(MODEL_DIRECTORY, expected_manifest_sha256=MANIFEST_SHA256)

FIELD_LIMITS = {
    "method": 7,
    "path": 5131,
    "query": 2120,
    "body": 11033,
}

MAX_REQUEST_BYTES = 11077

MAX_MESSAGE_BYTES = MAX_REQUEST_BYTES * 6 + 4096
