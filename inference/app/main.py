from contextlib import asynccontextmanager
from time import perf_counter_ns

from anyio import CapacityLimiter, to_thread
from fastapi import FastAPI, HTTPException, Request

from app.config import (
    MODEL_DIRECTORY,
    MANIFEST_SHA256,
    CANDIDATE_ID,
    FIELD_LIMITS,
    MAX_REQUEST_BYTES,
    MAX_MESSAGE_BYTES,
)

from src.artifacts import load_bundle
from src.validation import parse_http_json


@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.bundle = load_bundle(
        MODEL_DIRECTORY,
        expected_manifest_sha256=MANIFEST_SHA256,
    )

    app.state.inference_limiter = CapacityLimiter(1)

    try:
        yield
    finally:
        app.state.bundle = None


app = FastAPI(
    title="ML Security Center - Inference",
    version="0.1.0",
    lifespan=lifespan,
)


def get_bundle(request: Request):

    bundle = getattr(request.app.state, "bundle", None)

    if bundle is None:
        raise HTTPException(
            status_code=503,
            detail="Modelo no disponible",
        )

    return bundle


@app.get("/health")
def health():

    return {"status": "ok"}


@app.get("/ready")
def ready(request: Request):

    get_bundle(request)

    return {"status": "ready"}


@app.get("/api/v1/model")
def model_information(request: Request):

    bundle = get_bundle(request)

    return {
        "candidate_id": CANDIDATE_ID,
        "model_id": bundle.model_id,
        "experiment_id": bundle.experiment_id,
        "bundle_version": bundle.bundle_version,
        "contract_version": bundle.contract_version,
        "n_features": bundle.vectorizer.n_features,
        "manifest_sha256": MANIFEST_SHA256,
    }


def classify_request(content: bytes, bundle):

    service_start = perf_counter_ns()

    try:
        observation = parse_http_json(
            content,
            max_message_bytes=MAX_MESSAGE_BYTES,
            field_limits=FIELD_LIMITS,
            max_request_bytes=MAX_REQUEST_BYTES,
        )

    except ValueError:
        raise HTTPException(
            status_code=422,
            detail="Solicitud incompatible con el contrato HTTP",
        ) from None

    inference_start = perf_counter_ns()

    try:
        representation = bundle.vectorizer.transform(
            [observation]
        )

        result = bundle.estimator.predict_with_scores(
            representation
        )

        prediction = result.predictions[0].value

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error durante la inferencia",
        ) from None

    inference_end = perf_counter_ns()

    return {
        "status": "ok",
        "prediction": prediction,
        "candidate_id": CANDIDATE_ID,
        "model_id": bundle.model_id,
        "bundle_version": bundle.bundle_version,
        "contract_version": bundle.contract_version,
        "timing": {
            "inference_ms": round(
                (inference_end - inference_start) / 1_000_000,
                4,
            ),
            "processing_ms": round(
                (inference_end - service_start) / 1_000_000,
                4,
            ),
        },
    }


@app.post("/api/v1/classify")
async def classify(request: Request):

    bundle = get_bundle(request)

    content_type = (
        request.headers.get("content-type", "")
        .split(";")[0]
        .strip()
        .lower()
    )

    if content_type != "application/json":
        raise HTTPException(
            status_code=415,
            detail="Se requiere application/json",
        )

    content = bytearray()

    async for chunk in request.stream():

        if len(content) + len(chunk) > MAX_MESSAGE_BYTES:
            raise HTTPException(
                status_code=413,
                detail="Mensaje demasiado grande",
            )

        content.extend(chunk)

    return await to_thread.run_sync(
        classify_request,
        bytes(content),
        bundle,
        limiter=request.app.state.inference_limiter,
    )
