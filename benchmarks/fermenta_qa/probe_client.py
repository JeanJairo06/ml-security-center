"""Emisor común de sondas explícitas del perfil vigente, sin cookies de negocio."""

import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def submit_probe(credentials, probe):
    started = time.time()
    request = Request("http://observation-collector:8090/v1/observations", data=b"", method="POST", headers={
        "X-Integration-ID": credentials["integration_id"], "X-Integration-Key": credentials["integration_key"],
        "X-Observed-Method": probe["method"], "X-Observed-URI": probe["uri"],
        "X-Observed-Content-Length": probe["observed_content_length"],
    })
    try:
        with urlopen(request, timeout=3) as response:
            status = response.status
    except HTTPError as error:
        status = error.code
    except Exception:
        status = 0
    return {"status": status, "started": started, "completed": time.time()}
