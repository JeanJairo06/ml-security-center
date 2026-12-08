"""Lanzamiento exclusivo sin red; conserva evidencia y nunca reintenta inferencias."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "reports/oe6/inmobiliaria_benign_v1_evaluation"
IMAGE = "sha256:24425761aa1baa0e08ec92ed235a358bb76e367af5d20a5b677d23a0d823dbb4"
NAME = "oe604-inmobiliaria-benign-v1-native"


def docker(*arguments):
    return subprocess.run(["docker", *arguments], text=True, capture_output=True, check=True)


def main():
    if (EVIDENCE / "results.json").exists() or (EVIDENCE / "execution.json").exists():
        raise ValueError("Evidencia existente: no se permite repetir ni sobrescribir esta evaluación.")
    review = json.loads((EVIDENCE / "preflight.json").read_text())
    paths = {
        "benchmarks/inmobiliaria_qa/benign_v1/collection.json": review["collection_sha256"],
        "benchmarks/inmobiliaria_qa/benign_v1/freeze.json": review["freeze_sha256"],
        "benchmarks/inmobiliaria_qa/collection.py": review["builder_sha256"],
        "reports/oe6/oe604_inmobiliaria_portabilidad.json": review["functional_evidence_sha256"],
        "inference/models/F03/model.joblib": "9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f",
        "inference/models/F03/manifest.json": "cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20",
    }
    before = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in paths}
    if before != paths or not review["current_user_authorizes_descriptive_inference"]:
        raise ValueError("Fallo de integridad/autorización previo al lanzamiento.")
    if docker("image", "inspect", IMAGE, "--format", "{{.Id}}").stdout.strip() != IMAGE:
        raise ValueError("Imagen distinta de la fijada.")
    arguments = ["create", "--name", NAME, "--network", "none", "--read-only",
                 "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                 "--user", f"{os.getuid()}:{os.getgid()}", "--workdir", "/app",
                 "--env", "PYTHONDONTWRITEBYTECODE=1", "--entrypoint", "python"]
    for source, target, readonly in (
        (ROOT / "inference/models/F03", "/models/F03", True),
        (ROOT / "benchmarks/inmobiliaria_qa", "/benchmarks/inmobiliaria_qa", True),
        (ROOT / "benchmarks/fermenta_qa/evaluate_benign_bank.py", "/benchmarks/fermenta_qa/evaluate_benign_bank.py", True),
        (ROOT / "reports/oe6/oe604_inmobiliaria_portabilidad.json", "/reference/portability.json", True),
        (EVIDENCE, "/evidence", False),
    ):
        arguments.extend(["--mount", f"type=bind,src={source},dst={target}" + (",readonly" if readonly else "")])
    arguments.extend([IMAGE, "/benchmarks/inmobiliaria_qa/evaluate_benign_bank.py"])
    execution = {"phase": "created_not_started", "automatic_retry_allowed": False,
                 "created_at_utc": datetime.now(timezone.utc).isoformat(),
                 "launcher_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 "protected_sha256_before": before, "command": ["docker", *arguments]}
    # La reserva exclusiva persiste incluso si falla Docker antes de la inferencia.
    with (EVIDENCE / "execution.json").open("x") as stream:
        json.dump(execution, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    created = False
    try:
        docker(*arguments)
        created = True
        inspected = json.loads(docker("inspect", NAME).stdout)[0]
        execution["isolation"] = {"image_id": inspected["Image"],
            "network": inspected["HostConfig"]["NetworkMode"],
            "root_readonly": inspected["HostConfig"]["ReadonlyRootfs"],
            "cap_drop": inspected["HostConfig"]["CapDrop"],
            "security_opt": inspected["HostConfig"]["SecurityOpt"],
            "mounts": [{"destination": m["Destination"], "read_write": m["RW"]} for m in inspected["Mounts"]]}
        isolation = execution["isolation"]
        if (isolation["network"] != "none" or not isolation["root_readonly"] or isolation["image_id"] != IMAGE
                or any(m["read_write"] != (m["destination"] == "/evidence") for m in isolation["mounts"])):
            raise ValueError("El contenedor creado no coincide con el aislamiento requerido.")
        completed = docker("start", "--attach", NAME)
        execution["attached_command_returncode"] = completed.returncode
        state = json.loads(docker("inspect", NAME).stdout)[0]["State"]
        execution["container_state"] = {key: state[key] for key in ("Status", "ExitCode", "OOMKilled", "StartedAt", "FinishedAt")}
        execution["phase"] = "finished"
        if state["ExitCode"] != 0:
            raise RuntimeError("La pasada terminó con error; se conserva evidencia y no se reintenta.")
        print(completed.stdout, end="")
    except Exception as error:
        execution["failure_type"] = type(error).__name__
        raise
    finally:
        execution["protected_sha256_after"] = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in paths}
        execution["protected_artifacts_unchanged"] = execution["protected_sha256_after"] == before
        if created:
            cleanup = subprocess.run(["docker", "rm", NAME], text=True, capture_output=True)
            execution["container_removed"] = cleanup.returncode == 0
        execution["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
        (EVIDENCE / "execution.json").write_text(json.dumps(execution, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
