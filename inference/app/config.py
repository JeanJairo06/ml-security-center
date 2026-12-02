from pathlib import Path

MODEL_DIRECTORY = Path("/models/F03")

MANIFEST_SHA256 = (
    "cb5cec214286628ea0323acba2f8cda0d"
    "34c93a77a52f968af12120e1b0afa20"
)

CANDIDATE_ID = "F03"

FIELD_LIMITS = {
    "method": 7,
    "path": 5131,
    "query": 2120,
    "body": 11033,
}

MAX_REQUEST_BYTES = 11077

MAX_MESSAGE_BYTES = MAX_REQUEST_BYTES * 6 + 4096
