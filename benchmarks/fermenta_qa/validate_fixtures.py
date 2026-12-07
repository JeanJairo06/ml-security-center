"""Valida sobres explícitos con el parser congelado, sin cargar ni ejecutar F03."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "inference"))

from app.config import FIELD_LIMITS, MAX_MESSAGE_BYTES, MAX_REQUEST_BYTES
from src.validation import parse_http_json


def main():
    path = Path(__file__).with_name("fixtures.json")
    content = path.read_bytes()
    fixtures = json.loads(content)
    seen = set()
    formats = Counter()
    flows = Counter()
    for case in fixtures["cases"]:
        if case["case_id"] in seen:
            raise ValueError("ID de fixture repetido.")
        seen.add(case["case_id"])
        envelope = case["envelope"]
        parse_http_json(
            json.dumps(envelope, ensure_ascii=False, separators=(",", ":")).encode(),
            field_limits=FIELD_LIMITS,
            max_request_bytes=MAX_REQUEST_BYTES,
            max_message_bytes=MAX_MESSAGE_BYTES,
        )
        raw = envelope["predictors"]["body"]["raw"]
        if raw is not None:
            body = json.loads(raw)
            if not isinstance(body.get("components"), list):
                raise ValueError("Se requiere una proyección de componentes JSON.")
            for component in body["components"]:
                if set(component) != {"updates", "calls"}:
                    raise ValueError("La proyección solo admite updates/calls; no snapshots ni tokens.")
        formats[case["format"]] += 1
        flows[case["flow"]] += 1
    print(json.dumps({
        "fixture_version": fixtures["fixture_version"],
        "fixtures_sha256": hashlib.sha256(content).hexdigest(),
        "valid_contract_envelopes": len(seen),
        "formats": dict(formats),
        "flows": dict(flows),
        "model_loaded": False,
        "inference_executed": False,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
